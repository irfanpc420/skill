"""Analyze experiment.csv using the ab-test-analyst contract."""
import argparse
import csv
import json
import math
from pathlib import Path


def require(ok, message):
    if not ok:
        raise ValueError(message)


def fields(data, expected):
    require(type(data) is dict and set(data) == set(expected.split()),
            "Expected these settings only: " + expected)


def label(value):
    return isinstance(value, str) and value.isprintable() and value.strip() == value and bool(value)


def read_csv(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        reader = csv.reader(f, strict=True)
        header = next(reader, [])
        require(len(header) == len(COLUMNS) and set(header) == set(COLUMNS),
                "Expected CSV columns: " + ", ".join(COLUMNS))
        rows = []
        for row in reader:
            require(len(row) == len(header) and all(map(label, row)),
                    f"Missing, padded, extra or invalid field at line {reader.line_num}")
            rows.append(dict(zip(header, row)))
        require(rows, "No data rows")
        return rows


def unique(pairs):
    result = dict(pairs)
    require(len(result) == len(pairs), "Duplicate JSON key")
    return result


def run(config, path):
    return analyze(config, read_csv(path))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", type=Path, help="JSON settings file")
    parser.add_argument("--csv", type=Path, help="Override the CSV beside the settings file")
    parser.add_argument("--out", type=Path, help="Optional new JSON report path")
    args = parser.parse_args()
    try:
        config = json.loads(args.case.read_text(encoding="utf-8-sig"), object_pairs_hook=unique)
        result = run(config, args.csv or args.case.with_name(FILE))
        text = json.dumps(result, indent=2, allow_nan=False) + "\n"
        if args.out:
            with args.out.open("x", encoding="utf-8") as dest:
                dest.write(text)
        else:
            print(text, end="")
    except (ValueError, OSError, csv.Error, OverflowError) as exc:
        parser.error(str(exc))


FILE = "experiment.csv"
COLUMNS = "unit arm converted".split()


def wilson(k, n):
    # Two-sided 95% score bounds without continuity correction.
    z = 1.959963984540054
    p = k/n
    center = (p + z*z/(2*n))/(1 + z*z/n)
    radius = z * math.sqrt((p*(1-p) + z*z/(4*n))/n)/(1 + z*z/n)
    return max(0, center-radius), min(1, center+radius)


def analyze(config, rows):
    fields(config, "planned_n treatment_share min_lift_pp")
    target = config["planned_n"]
    share = config["treatment_share"]
    minimum = config["min_lift_pp"]
    require(type(target) is int and 40 <= target <= 100000000, "Invalid planned_n")
    require(type(share) in (float, int) and 0.01 <= share <= 0.99, "Invalid allocation")
    require(type(minimum) in (float, int) and 0 <= minimum < 100, "Invalid lift threshold")
    units = set()
    counts = {"control": [0, 0], "treatment": [0, 0]}
    for index, row in enumerate(rows, 1):
        unit, arm, outcome = row["unit"], row["arm"], row["converted"]
        require(unit not in units, f"Repeated randomization unit at record {index}")
        units.add(unit)
        require(arm in counts and outcome in ("0", "1"), f"Invalid row at record {index}")
        counts[arm][0] += int(outcome)
        counts[arm][1] += 1
    n = len(units)
    k0, n0 = counts["control"]
    k1, n1 = counts["treatment"]
    reasons = []
    if n != target:
        reasons.append("horizon")
    if n * min(share, 1-share) < 10:
        ratio_p = None
        reasons.append("small_expected_arm")
    else:
        z = abs(n1 - n*share) / math.sqrt(n*share*(1-share))
        ratio_p = math.erfc(z/math.sqrt(2))
        if ratio_p < 0.001:
            reasons.append("allocation_mismatch")
    if min(k0, n0-k0, k1, n1-k1) < 10:
        reasons.append("sparse_cells")
    result = dict(n=n, planned_n=target, min_lift_pp=minimum, treatment_share=share,
                  arms={a: dict(converted=k, n=m, rate=k/m if m else None)
                        for a, (k, m) in counts.items()}, ratio_p=ratio_p,
                  reasons=reasons, decision="hold", lift_pp=None, interval_pp=None)
    if reasons:
        return result
    # Newcombe method 10 for the difference of independent proportions.
    a, b = k0/n0, k1/n1
    low0, high0 = wilson(k0, n0)
    low1, high1 = wilson(k1, n1)
    diff = b - a
    lower = 100 * (diff - math.hypot(b-low1, high0-a))
    upper = 100 * (diff + math.hypot(high1-b, a-low0))
    result.update(lift_pp=100*diff, interval_pp=[lower, upper],
                  decision="above_threshold" if lower > minimum else
                           "harm" if upper < 0 else
                           "below_threshold" if upper < minimum else "inconclusive")
    return result


if __name__ == "__main__":
    main()
