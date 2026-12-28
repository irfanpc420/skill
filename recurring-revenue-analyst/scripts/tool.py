"""Analyze mrr.csv using the recurring-revenue-analyst contract."""
import argparse
import csv
from collections import Counter
import json
from pathlib import Path
import re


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


FILE = "mrr.csv"
COLUMNS = "account currency opening closing paid_before".split()


def cents(value):
    require(label(value) and re.fullmatch(r"(?:0|[1-9][0-9]{0,12})\.[0-9]{2}", value),
            "Use nonnegative amounts like 123.45")
    return int(value.replace(".", ""))


def analyze(config, rows):
    fields(config, "currency expected_opening expected_closing expected_accounts")
    currency = config["currency"]
    require(label(currency) and re.fullmatch("[A-Z]{3}", currency), "Invalid currency")
    require(type(config["expected_accounts"]) is int and config["expected_accounts"] == len(rows),
            "Reconcile the distinct account count")
    totals = Counter()
    counts = Counter()
    seen = set()
    start = end = 0
    for index, row in enumerate(rows, 1):
        key = row["account"]
        require(key not in seen, f"Duplicate account at record {index}")
        seen.add(key)
        require(row["currency"] == currency, "Mixed currency")
        a, b = cents(row["opening"]), cents(row["closing"])
        paid = row["paid_before"]
        require(paid in ("0", "1") and (not a or paid == "1"),
                "Confirm prior history for every opening subscriber")
        start += a
        end += b
        if a == b:
            kind = "flat" if a else "inactive"
        elif not a:
            kind = "reactivation" if paid == "1" else "new"
        elif not b:
            kind = "churn"
        else:
            kind = "expansion" if b > a else "contraction"
        totals[kind] += b - a
        counts[kind] += 1
    require(start == cents(config["expected_opening"]) and end == cents(config["expected_closing"]),
            "Snapshot controls disagree. Check coverage, dates and units")
    require(start + sum(totals.values()) == end, "Unbalanced change")
    gross = start + totals["churn"] + totals["contraction"]
    net = gross + totals["expansion"]
    categories = "new reactivation expansion contraction churn flat inactive".split()
    return dict(currency=currency, opening_cents=start, closing_cents=end, accounts=len(seen),
                movements={name: dict(accounts=counts[name], delta_cents=totals[name])
                           for name in categories},
                grr=gross/start if start else None, nrr=net/start if start else None)


if __name__ == "__main__":
    main()
