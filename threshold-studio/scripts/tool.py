"""Validate or build an offline Threshold Studio tour. No remote dependencies."""
import argparse
import html
import json
import math
from pathlib import Path
import re
import subprocess
import tempfile
from urllib.parse import urlsplit

TEMPLATE = Path(__file__).resolve().parents[1] / "template"
MODES = {"arcade", "reef", "orbit", "film", "panorama"}


def check(ok, message):
    if not ok:
        raise ValueError(message)


def fields(obj, keys):
    check(isinstance(obj, dict) and not set(obj) - set(keys.split()), "Unknown project field")


def label(value, length=90):
    check(isinstance(value, str) and value.strip() and value.isprintable()
          and len(value) <= length, f"Expected plain text up to {length} characters")
    return value


def number(n, lo=0, hi=1):
    check(type(n) in (float, int) and math.isfinite(n) and lo <= n <= hi, "Invalid number")


def validate(data, release=False):
    fields(data, "brand label action url accent mode sample stops video count focus curve")
    mode = data["mode"]
    check(mode in MODES and type(data["sample"]) is bool, "Check mode and sample flag")
    label(data["brand"], 22)
    label(data["label"], 38)
    label(data["action"], 22)
    check(re.fullmatch(r"#[0-9a-fA-F]{6}", data["accent"]), "Use six-digit hex")
    if "url" in data:
        url = label(data["url"], 500)
        parsed = urlsplit(url)
        check(parsed.scheme == "https" and parsed.hostname and not parsed.username
              and "\\" not in url and not re.search(r"\s", url), "Use a direct HTTPS action")
    check(not release or (not data["sample"] and "url" in data),
          "Release requires confirmed content and an HTTPS destination")
    if mode == "film":
        label(data["video"], 240)
        count = data.get("count", 96)
        number(count, 8, 360)
        check(type(count) is int, "Integer frame count required")
        number(data.get("focus", .5))
        curve = data.get("curve", [[0, 0], [1, 1]])
        check(isinstance(curve, list) and 2 <= len(curve) <= 64 and curve[0] == [0, 0]
              and curve[-1] == [1, 1], "Anchor film time at both ends")
        cursor, progress = -1, 0
        for x, y in curve:
            number(x)
            number(y)
            check(x > cursor and y >= progress, "Expected ordered film timing")
            cursor, progress = x, y
    else:
        check(not {"video", "count", "focus", "curve"}.intersection(data), "Film fields require film mode")
    stops = data["stops"]
    check(isinstance(stops, list) and 2 <= len(stops) <= 8, "Use two to eight stops")
    ids, previous = set(), -1
    for stop in stops:
        fields(stop, "id title at copy spot detail paths" + (" image yaw" if mode == "panorama" else ""))
        key = label(stop["id"], 40)
        check(re.fullmatch("[a-z][a-z0-9-]*", key) and key not in ids, "Invalid or repeated stop ID")
        ids.add(key)
        number(stop["at"])
        check(stop["at"] - previous >= .039999, "Separate ordered stops by at least .04")
        previous = stop["at"]
        for field, maximum in (("title", 38), ("copy", 155), ("spot", 36), ("detail", 750)):
            label(stop[field], maximum)
        if mode == "panorama":
            label(stop["image"], 240)
            number(stop.get("yaw", 0), -180, 180)
    for s in stops:
        routes = s.get("paths", [])
        check(isinstance(routes, list) and len(routes) <= 4 and len(set(routes)) == len(routes)
              and all(r in ids and r != s["id"] for r in routes), "Invalid stop path")
    check(stops[0]["at"] == 0 and previous == 1, "Start at 0 and finish at 1")
    return data


def shortcuts(stops):
    links = {s["id"]: s.get("paths", []) for s in stops}
    start = stops[0]["id"]
    paths = {start: [start]}
    pending = [start]
    for src in pending:
        for dest in links[src]:
            if dest not in paths:
                paths[dest] = paths[src]+[dest]
                pending.append(dest)
    return dict(routes=paths, outside_shortcuts=sorted(links.keys()-paths.keys()))


def asset(root, name, suffixes):
    p = (root / name).resolve()
    check(p.is_relative_to(root) and p.is_file() and p.suffix.lower() in suffixes,
          "Missing or invalid project media")
    return p


def prepare(d, root, output):
    if d["mode"] == "film":
        video = asset(root, d["video"], (".mp4", ".webm", ".mov", ".mkv"))
        args = ["-v", "error", "-protocol_whitelist", "file"]
        seconds = float(subprocess.check_output(["ffprobe", *args, "-show_entries", "format=duration",
                       "-of", "csv=p=0", str(video)], timeout=25))
        number(seconds, .5, 60)
        n = d.get("count", 96)
        rate = n / seconds
        for width in (768, 1440):
            vf = (f"setpts=PTS-STARTPTS,fps={rate:.10f},"
                  f"scale=w='min({width},iw)':h='min({width},ih)':force_original_aspect_ratio=decrease,"
                  "tpad=stop=2:stop_mode=clone")
            subprocess.run(["ffmpeg", "-nostdin", *args, "-i", str(video), "-an", "-vf", vf,
                            "-c:v", "libwebp", "-quality", "82", "-frames:v", str(n), "-start_number", "0",
                            str(output / f"{width}-%d.webp")], check=True, timeout=240)
            check(len(list(output.glob(f"{width}-*.webp"))) == n, "Check source duration and frame rate")
    if d["mode"] == "panorama":
        from PIL import Image, ImageOps
        for i, s in enumerate(d["stops"]):
            path = asset(root, s["image"], (".jpg", ".jpeg", ".png", ".webp"))
            with Image.open(path) as raw:
                check(raw.width * raw.height <= 40000000, "Oversized panorama")
                img = ImageOps.exif_transpose(raw)
                check(img.width == img.height * 2, "Expected a 2:1 equirectangular panorama")
                img.thumbnail((4096, 2048))
                img.convert("RGB").save(output / f"pano-{i}.webp", quality=88)


def page(d):
    escape = html.escape
    public = {k: v for k, v in d.items() if k != "video"}
    public["stops"] = [{k: v for k, v in s.items() if k != "image"} for s in d["stops"]]
    fallback = "".join("<h2>" + escape(s["title"]) + "</h2><p>" + escape(s["copy"]) +
                       "</p><p>" + escape(s["detail"]) + "</p>" for s in d["stops"])
    if "url" in d:
        fallback += f'<a href="{escape(d["url"])}">{escape(d["action"])}</a>'
    files = ["world.js", "player.js"]
    values = dict(data=json.dumps(public, ensure_ascii=True).replace("<", r"\u003c"),
                  css=(TEMPLATE/"tour.css").read_text(encoding="utf-8"),
                  brand=escape(d["brand"]), fallback=fallback, accent=d["accent"],
                  script="\n".join((TEMPLATE/f).read_text(encoding="utf-8") for f in files))
    return re.sub(r"@@(\w+)@@", lambda m: values[m[1]], (TEMPLATE/"tour.html").read_text(encoding="utf-8"))


def build(data, root, out, budget=48):
    check(not out.exists(), "Use a new destination")
    out.parent.mkdir(exist_ok=True, parents=True)
    with tempfile.TemporaryDirectory(dir=out.parent) as tmp:
        folder = Path(tmp)/"site"
        folder.mkdir()
        prepare(data, root, folder)
        (folder/"index.html").write_text(page(data), encoding="utf-8")
        total = sum(f.stat().st_size for f in folder.iterdir())
        check(total <= budget * 1024**2, "Export exceeds MiB budget. Reduce frame count or resolution.")
        folder.rename(out)
    return total


def unique(rows):
    check(len(dict(rows)) == len(rows), "Repeated JSON key")
    return dict(rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", type=Path)
    parser.add_argument("--out", type=Path, help="New site folder. Omit to validate the plan only.")
    parser.add_argument("--release", action="store_true", help="Require confirmed copy and a real action")
    parser.add_argument("--max-mib", type=int, default=48)
    args = parser.parse_args()
    try:
        path = args.project.resolve()
        data = validate(json.loads(path.read_text(encoding="utf-8-sig"), object_pairs_hook=unique), args.release)
        report = dict(shortcuts=shortcuts(data["stops"]), mode=data["mode"],
                      sample=data["sample"], stops=[s["id"] for s in data["stops"]])
        if args.out:
            report["bytes"] = build(data, path.parent, args.out.absolute(), args.max_mib)
        print(json.dumps(report, indent=2))
    except (ValueError, TypeError, KeyError, OSError, OverflowError, ImportError, subprocess.SubprocessError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
