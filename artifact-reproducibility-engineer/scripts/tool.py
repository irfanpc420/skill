"""Compare two build manifests and isolate packaging drift."""

import argparse
import json
from pathlib import Path


def require(ok, message):
    if not ok:
        raise ValueError(message)


def number(value, name, minimum=0):
    require(
        type(value) is int and value >= minimum,
        f"{name} must be an integer >= {minimum}",
    )
    return value


def label(value):
    require(isinstance(value, str) and value.strip(), "Use nonempty text identifiers")
    return value


def rows(value):
    require(isinstance(value, list) and value, "Expected a nonempty list")
    return value


def distinct(pairs):
    obj = dict(pairs)
    require(len(obj) == len(pairs), "Duplicate JSON key")
    return obj


def invalid_number(_):
    raise ValueError("Use finite JSON numbers")


def index(records):
    import re

    result = {}
    for r in rows(records):
        p = label(r["path"])
        require(
            p not in result
            and not set(p.split("/")) & {"", ".", ".."}
            and chr(92) not in p,
            "Use unique relative paths",
        )
        require(re.fullmatch("[0-7]{4}", r["mode"]), "Use four octal mode digits")
        result[p] = (
            label(r["digest"]),
            number(r["bytes"], "bytes"),
            r["mode"],
            number(r["mtime"], "mtime"),
        )
    return result


def run(case):
    a, b = index(case["build_a"]), index(case["build_b"])
    changed, metadata = {}, []
    for k in sorted(a.keys() & b.keys()):
        diff = [
            field
            for i, field in enumerate(["digest", "bytes", "mode", "mtime"])
            if a[k][i] != b[k][i]
        ]
        if diff == ["mtime"]:
            metadata.append(k)
        elif diff:
            changed[k] = diff
    return dict(
        same_manifest=a == b,
        added=sorted(b.keys() - a.keys()),
        removed=sorted(a.keys() - b.keys()),
        changes=changed,
        timestamp_only=metadata,
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", type=Path, help="Local JSON input, up to 8 MiB")
    args = parser.parse_args()
    try:
        with args.case.open("rb") as source:
            raw = source.read(8388609)
        require(len(raw) <= 8388608, "Input exceeds 8 MiB")
        data = json.loads(
            raw.decode("utf-8-sig"),
            object_pairs_hook=distinct,
            parse_constant=invalid_number,
        )
        require(isinstance(data, dict), "Expected an object")
        print(json.dumps(run(data), indent=2, allow_nan=False))
    except KeyError as exc:
        parser.error(f"Missing field {exc}")
    except (TypeError, IndexError, AttributeError, OverflowError, RecursionError):
        parser.error("Invalid field type, size or nesting. Check examples/case.json")
    except (OSError, ValueError) as exc:
        parser.error("".join(c if c.isprintable() else " " for c in str(exc))[:220])


if __name__ == "__main__":
    main()
