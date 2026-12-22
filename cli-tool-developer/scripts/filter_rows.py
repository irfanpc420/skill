"""Filter JSON lines with a local projection spec."""
import argparse
import json
from pathlib import Path
import sys
from tool import transform, validate


def reject_constant(_):
    raise ValueError("Invalid JSON number")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("spec", type=Path)
    args = parser.parse_args()
    try:
        spec = json.loads(args.spec.read_text(encoding="utf-8"),parse_constant=reject_constant)
        validate(spec)
    except (ValueError, TypeError, KeyError, OSError) as exc:
        parser.error(str(exc))
    number = 0
    while raw := sys.stdin.buffer.readline(1048577):
        number += 1
        try:
            if len(raw) > 1048576:
                raise ValueError()
            item = transform(spec, json.loads(raw.decode("utf-8"),parse_constant=reject_constant))
            if item is not None:
                print(json.dumps(item, separators=(",",":"), allow_nan=False))
        except (ValueError, TypeError, KeyError, RecursionError):
            print(f"Invalid row {number}", file=sys.stderr)
            return 1
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except BrokenPipeError:
        sys.exit(1)
