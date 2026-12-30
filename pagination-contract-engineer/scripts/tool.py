"""Find cursor loops, duplicate rows and missing snapshot items."""

import argparse
import json
from pathlib import Path


def require(ok, message):
    if not ok:
        raise ValueError(message)


def label(value):
    require(isinstance(value, str) and value.strip(), "Use nonempty text identifiers")
    return value


def rows(value):
    require(isinstance(value, list) and value, "Expected a nonempty list")
    return value


def names(values):
    require(isinstance(values, list), "Expected a list of identifiers")
    result = {label(v) for v in values}
    require(len(result) == len(values), "Duplicate identifier")
    return result


def distinct(pairs):
    obj = dict(pairs)
    require(len(obj) == len(pairs), "Duplicate JSON key")
    return obj


def invalid_number(_):
    raise ValueError("Use finite JSON numbers")


def run(case):
    from collections import Counter

    expected = names(case["snapshot_ids"])
    seen, values, issues = set(), [], []
    want = None
    for i, p in enumerate(rows(case["cursor_pages"]), 1):
        if p["cursor"] != want or (i > 1 and want is None):
            issues.append([i, "broken_chain"])
        require(isinstance(p["ids"], list), "Expected page IDs")
        values.extend(label(k) for k in p["ids"])
        want = p["next"]
        if want is not None:
            if label(want) in seen:
                issues.append([i, "cursor_cycle"])
            seen.add(want)
    if want is not None:
        issues.append([i, "incomplete"])
    counts = Counter(values)
    ref = case["snapshot_ids"]
    mismatch = next((j for j, (a, b) in enumerate(zip(ref, values), 1) if a != b), None)
    if mismatch is None and len(ref) != len(values):
        mismatch = min(len(ref), len(values)) + 1
    return dict(
        hold=bool(issues or mismatch),
        first_mismatch=mismatch,
        issues=issues,
        duplicates=sorted(k for k, n in counts.items() if n > 1),
        missing=sorted(expected - counts.keys()),
        extra=sorted(counts.keys() - expected),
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
