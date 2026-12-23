"""Attribute ZIP size changes locally without publishing filenames by default."""
import argparse
from collections import Counter
import json
from pathlib import Path
from zipfile import ZipFile, BadZipFile


def index(path):
    with ZipFile(path) as z:
        items = z.infolist()
        if len(items) > 60000 or len(items) != len({x.filename for x in items}):
            raise ValueError("Ambiguous or oversized directory")
        if "AndroidManifest.xml" not in z.namelist():
            raise ValueError("Expected an APK")
        return {x.filename: x for x in items if not x.is_dir()}


def compare(before, after, show_paths=False):
    a, b = index(before), index(after)
    delta = Counter()
    changes = []
    native = Counter()
    abis = {"arm64-v8a", "armeabi-v7a", "x86", "x86_64", "riscv64"}
    for path in sorted(a.keys() | b.keys()):
        x, y = a.get(path), b.get(path)
        if x and y and (x.CRC, x.file_size, x.compress_size, x.compress_type) == (
                y.CRC, y.file_size, y.compress_size, y.compress_type):
            continue
        group = "other"
        for prefix in ("res/", "assets/", "lib/", "META-INF/"):
            if path.startswith(prefix):
                group = prefix[:-1]
        if path.endswith(".dex"):
            group = "dex"
        if path == "resources.arsc":
            group = "res"
        packed = (y.compress_size if y else 0) - (x.compress_size if x else 0)
        raw = (y.file_size if y else 0) - (x.file_size if x else 0)
        delta[group] += packed
        if group == "lib" and path.endswith(".so"):
            name = path.split("/")[1]
            native[name if name in abis else "other"] += packed
        row = {"group": group, "packed_delta": packed, "raw_delta": raw,
               "state": "added" if not x else "removed" if not y else "changed"}
        if show_paths:
            row["entry"] = path
        changes.append(row)
    total = after.stat().st_size - before.stat().st_size
    return {"native_packed_by_abi": dict(native), "apk_delta": total, "packed_by_group": dict(delta),
            "container_delta": total - sum(delta.values()), "changed_entries": len(changes),
            "largest": sorted(changes, key=lambda r: -abs(r["packed_delta"]))[:15]}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("before", type=Path)
    parser.add_argument("after", type=Path)
    parser.add_argument("--show-paths", action="store_true", help="Keep this output private")
    args = parser.parse_args()
    try:
        print(json.dumps(compare(args.before, args.after, args.show_paths), indent=2))
    except (ValueError, OSError, BadZipFile) as exc:
        parser.error(str(exc))
