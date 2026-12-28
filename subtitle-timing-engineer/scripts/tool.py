"""Align SRT to a video using piecewise linear time anchors. Export SRT or WebVTT."""
from bisect import bisect_right
from fractions import Fraction
import re


def milliseconds(text):
    m = re.fullmatch(r"(\d{2,}):([0-5]\d):([0-5]\d),(\d{3})", text)
    if not m:
        raise ValueError("Invalid timecode")
    h, m, s, ms = map(int, m.groups())
    return ((h*60+m)*60+s)*1000+ms


def stamp(n, vtt):
    sec, ms = divmod(n, 1000)
    minutes, s = divmod(sec, 60)
    h, m = divmod(minutes, 60)
    return f"{h:02}:{m:02}:{s:02}{'.' if vtt else ','}{ms:03}"


def align(case):
    cps = case.get("max_cps", 20)
    if type(cps) is not int or not 1 <= cps <= 100:
        raise ValueError("Use an integer reading rate between 1 and 100")
    reading = []
    pairs = case.get("anchors_ms", [[0, 0]])
    if not isinstance(pairs, list) or not pairs:
        raise ValueError("Missing anchors")
    xs, ys = [], []
    for x, y in pairs:
        if (type(x) is not int or type(y) is not int or min(x, y) < 0
                or xs and (x <= xs[-1] or y <= ys[-1])):
            raise ValueError("Use increasing integer anchors")
        xs.append(x)
        ys.append(y)

    def warp(t):
        i = bisect_right(xs, t)-1
        if i < 0:
            return t+ys[0]-xs[0]
        if i == len(xs)-1:
            return t+ys[i]-xs[i]
        return ys[i]+round(Fraction((t-xs[i])*(ys[i+1]-ys[i]), xs[i+1]-xs[i]))

    text = case["srt"].replace("\r\n", "\n").replace("\r", "\n").lstrip("\ufeff")
    cues, findings = [], []
    high = 0
    for index, block in enumerate(re.split(r"\n[ \t]*\n+", text.strip()), 1):
        lines = block.splitlines()
        if len(lines) < 3 or not lines[0].isdigit():
            raise ValueError("Expected numbered SRT")
        start, end = [warp(milliseconds(s)) for s in lines[1].split(" --> ")]
        body = lines[2:]
        if start < 0 or end <= start or any("-->" in s for s in body):
            raise ValueError("Negative, collapsed or invalid cue")
        chars = sum(len(s.strip()) for s in body)
        needed = (1000*chars + cps-1)//cps
        reading.append(dict(cue=index, required_ms=needed, extra_ms=max(0, needed-(end-start))))
        checks = dict(overlap=start < high, fast=1000*chars > cps*(end-start),
                      long_line=max(map(len, body)) > 42, excess_lines=len(body) > 2)
        for kind, issue in checks.items():
            if issue:
                findings.append({"cue": index, "issue": kind})
        cues.append((start, end, "\n".join(body)))
        high = max(high, end)
    for row, (_, end, _), (following, _, _) in zip(reading, cues, cues[1:]):
        row["gap_ms"] = max(0, following-end)
    return cues, dict(reading=reading, cues=len(cues), last_ms=high, findings=findings)


def encode(cues, vtt):
    result = ["WEBVTT\n\n"] if vtt else []
    for i, (a, b, body) in enumerate(cues, 1):
        if vtt:
            from html import escape
            body = escape(body, quote=False)
        result.append(f"{i}\n{stamp(a, vtt)} --> {stamp(b, vtt)}\n{body}\n\n")
    return "".join(result)


def run(case):
    return align(case)[1]


def main():
    import argparse
    import json
    from pathlib import Path

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", type=Path)
    parser.add_argument("--out", type=Path, help="New .srt or .vtt")
    parser.add_argument("--anchors", type=Path, help="JSON list of [source_ms, target_ms] pairs")
    args = parser.parse_args()
    try:
        raw = args.case.read_text(encoding="utf-8-sig")
        case = {"srt": raw} if args.case.suffix.lower() == ".srt" else json.loads(raw)
        if args.anchors:
            case["anchors_ms"] = json.loads(args.anchors.read_text(encoding="utf-8-sig"))
        cues, result = align(case)
        if args.out:
            if args.out.suffix.lower() not in (".srt", ".vtt"):
                raise ValueError("Unsupported output")
            with args.out.open("x", encoding="utf-8", newline="\n") as f:
                f.write(encode(cues, args.out.suffix.lower() == ".vtt"))
        print(json.dumps(result, indent=2, allow_nan=False))
    except (KeyError, TypeError, ValueError, OSError, AttributeError, OverflowError, IndexError) as exc:
        if isinstance(exc, KeyError):
            detail = f"Missing key {exc}"
        elif isinstance(exc, FileExistsError):
            detail = "Output exists. Choose a new path"
        elif isinstance(exc, OSError):
            detail = exc.strerror or "File access failed"
        else:
            detail = str(exc) or "Check the input structure"
        clean = "".join(c if c.isprintable() else " " for c in detail)
        parser.error(f"{type(exc).__name__}: {clean[:240]}")


if __name__ == "__main__":
    main()
