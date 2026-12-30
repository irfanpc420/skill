"""Separate first-run failures, retry masking and outcome flips."""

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
    groups = {}
    for r in rows(case["test_attempts"]):
        runs = groups.setdefault(label(r["test"]), {})
        seq = runs.setdefault(label(r["run"]), {})
        i = number(r["attempt"], "attempt", 1)
        require(
            i not in seq and type(r["passed"]) is bool,
            "Duplicate attempt or invalid outcome",
        )
        seq[i] = r["passed"]
    report = {}
    for test, runs in groups.items():
        first = final = masked = flips = 0
        outcomes = set()
        for seq in runs.values():
            require(max(seq) == len(seq), "Missing attempt in sequence")
            a = [seq[k] for k in sorted(seq)]
            outcomes.update(a)
            first += not a[0]
            final += not a[-1]
            masked += not a[0] and a[-1]
            flips += sum(x != y for x, y in zip(a, a[1:]))
        report[test] = dict(
            runs=len(runs),
            unstable=len(outcomes) > 1,
            first_failure_rate=first / len(runs),
            final_failure_rate=final / len(runs),
            masked=masked,
            flips=flips,
        )
    return dict(
        tests=report, unstable=sorted(k for k, v in report.items() if v["unstable"])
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
