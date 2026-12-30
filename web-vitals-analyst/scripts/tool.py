"""Measure p75 LCP, INP and CLS by page and device class."""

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

    floor = number(case["min_samples"], "min_samples", 1)
    groups, seen = {}, set()
    for r in rows(case["vital_samples"]):
        key = label(r["id"])
        require(key not in seen, "Repeated navigation ID")
        seen.add(key)
        groups.setdefault((label(r["page"]), label(r["device"])), []).append(r)
    segments = []
    for (page, device), group in sorted(groups.items()):
        metrics = {}
        for key, good, edge in (
            ("lcp_ms", 2500, 4000),
            ("inp_ms", 200, 500),
            ("cls", 0.1, 0.25),
        ):
            data = [r[key] for r in group if r.get(key) is not None]
            require(
                all(
                    type(v) in (int, float) and math.isfinite(v) and v >= 0
                    for v in data
                ),
                "Invalid " + key,
            )
            n = len(data)
            p = sorted(data)[(3 * n - 1) // 4] if n else None
            state = (
                "insufficient"
                if n < floor
                else "good"
                if p <= good
                else "poor"
                if p > edge
                else "needs_improvement"
            )
            metrics[key] = dict(n=n, coverage=n / len(group), p75=p, state=state)
        segments.append(
            dict(page=page, device=device, samples=len(group), metrics=metrics)
        )
    return dict(
        segments=segments,
        hold=any(m["state"] != "good" for s in segments for m in s["metrics"].values()),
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
