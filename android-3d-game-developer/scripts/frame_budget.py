"""Analyze a CSV of frame intervals in milliseconds."""
import argparse
import csv
import json
import math


def analyze(values, fps):
    values = list(values)
    data = sorted(values)
    if not data or not all(math.isfinite(x) and x > 0 for x in [fps, *data]):
        raise ValueError("Expected positive finite FPS and frame intervals")
    budget = 1000 / fps
    run = longest = 0
    start = None
    for i, value in enumerate(values, 1):
        run = run + 1 if value > budget else 0
        if run > longest:
            longest = run
            start = i - run + 1
    excess = math.fsum(max(0, x - budget) for x in values)

    def pct(p):
        return data[math.ceil(len(data) * p) - 1]
    return dict(longest_streak=longest, first_frame_of_streak=start,
                excess_ms=round(excess, 3), frames=len(data), budget_ms=round(budget, 3),
                effective_fps=round(1000 * len(data) / sum(data), 2),
                p50_ms=pct(.5), p95_ms=pct(.95), p99_ms=pct(.99),
                worst_ms=data[-1], over_budget=sum(x > budget for x in data),
                above_double_budget=sum(x > 2 * budget for x in data))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv")
    parser.add_argument("--fps", type=float, default=30)
    args = parser.parse_args()
    try:
        with open(args.csv, encoding="utf-8-sig", newline="") as stream:
            print(json.dumps(analyze([float(row["frame_ms"]) for row in csv.DictReader(stream)],
                                     args.fps), indent=2))
    except (OSError, KeyError, ValueError, TypeError, csv.Error) as error:
        parser.error(str(error))
