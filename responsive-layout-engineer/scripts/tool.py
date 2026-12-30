"""Locate horizontal clipping and overlapping controls by viewport."""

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
    from itertools import combinations

    needed = names(rows(case["required_controls"]))
    limit = number(case["min_target"], "min_target", 1)
    report = []
    for sample in rows(case["layout_samples"]):
        width = number(sample["width"], "width", 1)
        boxes = sample["boxes"]
        require(isinstance(boxes, list) and len(boxes) <= 250, "Supply up to 250 boxes")
        found = names([b["id"] for b in boxes])
        overflow, small, hits = [], [], []
        for b in boxes:
            require(type(b["x"]) is int and type(b["y"]) is int, "Use integer origins")
            w, h = number(b["w"], "w", 1), number(b["h"], "h", 1)
            if b["x"] < 0 or b["x"] + w > width:
                overflow.append(b["id"])
            if min(w, h) < limit:
                small.append(b["id"])
        for a, b in combinations(boxes, 2):
            area = 1
            for axis, size in (("x", "w"), ("y", "h")):
                area *= max(
                    0, min(a[axis] + a[size], b[axis] + b[size]) - max(a[axis], b[axis])
                )
            if area:
                hits.append([a["id"], b["id"], area])
        report.append(
            dict(
                width=width,
                missing=sorted(needed - found),
                overflow=overflow,
                small=small,
                overlaps=hits,
            )
        )
    return dict(
        samples=report,
        hold=any(
            s[k] for s in report for k in ("missing", "overflow", "small", "overlaps")
        ),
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
