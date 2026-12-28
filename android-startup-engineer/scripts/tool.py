"""Compare timeToInitialDisplayMs runs from two AndroidX Macrobenchmark reports."""
import math
from statistics import median


def number(x):
    if type(x) not in (int, float) or x < 0 or not math.isfinite(x):
        raise ValueError("Expected a finite nonnegative number")
    return x


def extract(report, selection, metric):
    matches = [b for b in report["benchmarks"] if b["name"] == selection["name"]
               and b.get("className") == selection.get("className")
               and b.get("params", {}) == selection.get("params", {})]
    if len(matches) != 1:
        raise ValueError("Expected one exact benchmark")
    values = matches[0]["metrics"][metric]["runs"]
    if not isinstance(values, list) or not values:
        raise ValueError("Missing runs")
    data = sorted(number(x) for x in values)
    center = median(data)
    return dict(count=len(data), median_ms=center,
                mad_ms=median(abs(x-center) for x in data),
                p90_ms=data[math.ceil(.9*len(data))-1])


def run(case):
    metric = case.get("metric", "timeToInitialDisplayMs")
    if metric not in ("timeToInitialDisplayMs", "timeToFullDisplayMs"):
        raise ValueError("Unknown startup metric")
    a, b = case["baseline"], case["candidate"]
    left, right = (extract(r, case["selection"], metric) for r in (a, b))
    reasons = []
    contexts = [r.get("context", {}).get("build", {}) for r in (a, b)]
    for key in ("device", "fingerprint"):
        x, y = [c.get(key) for c in contexts]
        if not isinstance(x, str) or not x.strip() or x != y:
            reasons.append(key)
    if min(left["count"], right["count"]) < 5:
        reasons.append("few_runs")
    delta = right["median_ms"] - left["median_ms"]
    over = delta > number(case["max_increase_ms"])
    tail = right["p90_ms"] - left["p90_ms"]
    breaches = ["median"] if over else []
    if "max_p90_increase_ms" in case and tail > number(case["max_p90_increase_ms"]):
        breaches.append("p90")
    return dict(breaches=breaches, metric=metric, baseline=left, candidate=right, median_delta_ms=delta,
                p90_delta_ms=right["p90_ms"]-left["p90_ms"], hold_reasons=reasons,
                verdict="hold" if reasons else ("regressed" if breaches else "within"))


def main():
    import argparse
    import json
    from pathlib import Path

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", type=Path, help="Local JSON input")
    parser.add_argument("--reports", nargs=2, type=Path, metavar=("BEFORE", "AFTER"),
                        help="Replace embedded results with AndroidX benchmark JSON files")
    args = parser.parse_args()
    try:
        case = json.loads(args.case.read_text(encoding="utf-8-sig"))
        if not isinstance(case, dict):
            raise ValueError("Expected an object")
        if args.reports:
            for key, path in zip(("baseline", "candidate"), args.reports):
                case[key] = json.loads(path.read_text(encoding="utf-8-sig"))
        print(json.dumps(run(case), indent=2, allow_nan=False))
    except (OSError, ValueError, KeyError, TypeError, AttributeError, OverflowError, RecursionError) as exc:
        if isinstance(exc, KeyError):
            detail = f"Missing key {exc}"
        elif isinstance(exc, FileExistsError):
            detail = "Output exists. Choose a new path"
        elif isinstance(exc, OSError):
            detail = exc.strerror or "File access failed"
        else:
            detail = str(exc) or "Check the input structure"
        clean = "".join(c if c.isprintable() else " " for c in detail)
        parser.error(f"{type(exc).__name__}: {clean[:240]}")


if __name__ == "__main__":
    main()
