"""Local, read-only release evidence. Treat all input and output as private."""
import argparse
import hashlib
import json
import struct
import sys
import zipfile
from pathlib import Path

if __package__:
    from . import android, web
else:
    import android
    import web


def collect(mode, path, line=1, column=0):
    limit = (512 if mode == "apk" else 32) * 1024**2
    if not path.is_file() or path.stat().st_size > limit:
        raise ValueError("input size")
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    if mode == "apk":
        facts = android.inventory(path)
    else:
        data = json.loads(path.read_text(encoding="utf-8-sig"))
        facts = web.lookup(data, line, column) if mode == "map" else web.summary(data)
    return {"sha256": digest.hexdigest(), "facts": facts}


def changes(left, right, parts=()):
    if isinstance(left, dict) and isinstance(right, dict):
        for key in sorted(left.keys() | right.keys()):
            if key not in left or key not in right:
                yield {"field": ".".join(parts + (key,)),
                       "change": "added" if key in right else "removed",
                       "before": left.get(key), "after": right.get(key)}
            else:
                yield from changes(left[key], right[key], parts + (key,))
    elif left != right:
        row = {"field": ".".join(parts), "before": left, "after": right}
        if all(type(v) in (int, float) for v in (left, right)):
            row["delta"] = right - left
        yield row


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="mode", required=True)
    for mode in ("apk", "har", "map"):
        command = sub.add_parser(mode)
        command.add_argument("file", type=Path)
        if mode == "map":
            command.add_argument("line", type=int)
            command.add_argument("column", type=int)
        else:
            command.add_argument("--compare", type=Path)
    args = parser.parse_args()
    try:
        before = collect(args.mode, args.file, getattr(args, "line", 1), getattr(args, "column", 0))
        report = {"format": 1, "kind": args.mode, "input": before}
        if args.mode == "map":
            report["query"] = {"line": args.line, "column": args.column}
        if getattr(args, "compare", None):
            after = collect(args.mode, args.compare)
            report["comparison"] = after
            report["changes"] = list(changes(before["facts"], after["facts"]))
        print(json.dumps(report, indent=2, sort_keys=True, allow_nan=False))
        return 0
    except (OSError, LookupError, ValueError, TypeError, AttributeError, OverflowError,
            RuntimeError, struct.error, zipfile.BadZipFile, EOFError) as exc:
        print(f"Cannot read this artifact ({type(exc).__name__}). Check format and limits.",
              file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
