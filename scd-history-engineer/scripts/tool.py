"""Locate overlapping history intervals and ambiguous as-of joins."""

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


def run(case):
    import math

    groups, seen, issues, matches = {}, set(), [], {}
    for row in rows(case["versions"]):
        key, ver = label(row["key"]), label(row["id"])
        a = number(row["start"], "start")
        b = math.inf if row["end"] is None else number(row["end"], "end")
        require(ver not in seen and a < b, "Duplicate version or empty period")
        seen.add(ver)
        groups.setdefault(key, []).append((a, b, ver))
    for key, intervals in groups.items():
        until = None
        for a, b, v in sorted(intervals):
            if until is not None and a != until:
                issues.append(
                    dict(
                        key=key, at=a, version=v, kind="overlap" if a < until else "gap"
                    )
                )
            until = b if until is None else max(until, b)
    work = 0
    for row in rows(case["facts"]):
        fid, at = label(row["id"]), number(row["at"], "at")
        require(fid not in matches, "Repeated fact ID")
        history = groups.get(label(row["key"]), [])
        work += len(history)
        require(work <= 2000000, "Split the sample by business key")
        matches[fid] = sorted(v for a, b, v in history if a <= at < b)
    return dict(
        hold=bool(issues or any(len(v) != 1 for v in matches.values())),
        issues=issues,
        matches=matches,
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
