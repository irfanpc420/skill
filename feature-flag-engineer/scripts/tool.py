"""Audit progressive rollout cohorts and emergency shutoff behavior."""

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
    seen, first, issues, counts = set(), {}, [], {}
    for step in rows(case["flag_stages"]):
        key = label(step["id"])
        threshold = number(step["basis_points"], "basis_points")
        require(
            key not in seen and threshold <= 10000 and type(step["disabled"]) is bool,
            "Check stage settings",
        )
        seen.add(key)
        denied = names(step["excluded"])
        ids = set()
        counts[key] = 0
        for r in rows(step["decisions"]):
            subject = label(r["subject"])
            bucket = number(r["bucket"], "bucket")
            require(
                subject not in ids and bucket < 10000 and type(r["enabled"]) is bool,
                "Invalid or duplicate decision",
            )
            ids.add(subject)
            if first.setdefault(subject, bucket) != bucket:
                issues.append([key, subject, "bucket_drift"])
            expected = (
                not step["disabled"] and subject not in denied and bucket < threshold
            )
            if r["enabled"] != expected:
                issues.append(
                    [
                        key,
                        subject,
                        "unexpected_on" if r["enabled"] else "unexpected_off",
                    ]
                )
            counts[key] += r["enabled"]
    return dict(hold=bool(issues), enabled=counts, issues=issues)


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
