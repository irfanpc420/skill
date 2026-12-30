"""Check forecast leakage and compare errors by horizon."""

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


def metrics(group):
    total = sum(r["actual"] for r in group)
    result = dict(n=len(group), volume=total)
    for m in ("baseline", "candidate"):
        errors = [r[m] - r["actual"] for r in group]
        absolute = sum(map(abs, errors))
        result[m] = dict(
            mae=absolute / len(group),
            bias=sum(errors) / len(group),
            wape=absolute / total if total else None,
        )
    return result


def run(case):
    groups, seen, actual = {}, set(), {}
    data = rows(case["forecast_rows"])
    for r in data:
        for key in ("origin", "cutoff", "target", "actual", "candidate", "baseline"):
            number(r[key], key)
        require(r["cutoff"] <= r["origin"] < r["target"], "Leaked or nonfuture target")
        k = label(r["series"]), r["target"]
        key = k, r["origin"]
        require(
            key not in seen and actual.setdefault(k, r["actual"]) == r["actual"],
            "Duplicate forecast or inconsistent actual",
        )
        seen.add(key)
        groups.setdefault(str(r["target"] - r["origin"]), []).append(r)
    return dict(
        overall=metrics(data), horizons={k: metrics(v) for k, v in groups.items()}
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
