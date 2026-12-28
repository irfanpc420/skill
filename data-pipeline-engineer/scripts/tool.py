"""Validate a CSV sample and retain an auditable reconciliation summary."""
import csv
from datetime import date
from decimal import Decimal, localcontext
from io import StringIO
import re


def convert(value, kind):
    value = value.strip()
    if not value:
        raise ValueError("missing")
    if kind == "text":
        return value
    if kind == "int" and re.fullmatch("[+-]?[0-9]+", value):
        return int(value)
    if kind == "decimal" and re.fullmatch(r"[+-]?[0-9]+(?:\.[0-9]+)?", value):
        return str(Decimal(value))
    if kind == "date" and re.fullmatch(r"\d{4}-\d{2}-\d{2}", value):
        return date.fromisoformat(value).isoformat()
    raise ValueError("type")


def run(case):
    schema, key = case["schema"], case["key"]
    if not isinstance(key, list) or len(set(key)) != len(key):
        raise ValueError("Expected unique key columns")
    if not key or not set(key) <= schema.keys() or not set(schema.values()) <= {"text","int","date","decimal"}:
        raise ValueError("Invalid key or schema")
    seen, valid, rejected, duplicates = {}, [], [], []
    try:
        records = csv.reader(StringIO(case["csv"], newline=""), strict=True)
        fields = next(records, [])
        if len(fields) != len(schema) or set(fields) != schema.keys():
            raise ValueError("Unexpected header")
        for number, values in enumerate(records, 2):
            if len(fields) != len(values):
                rejected.append([number, "column_count"])
                continue
            row = {}
            for name, value in zip(fields, values):
                try:
                    row[name] = convert(value, schema[name])
                except ValueError:
                    rejected.append([number, "invalid_" + name])
                    break
            else:
                def canonical(k):
                    return Decimal(row[k]) if schema[k] == "decimal" else row[k]
                identity = tuple(canonical(k) for k in key)
                if identity in seen:
                    first_number, first_row = seen[identity]
                    changed = [k for k in schema if canonical(k) != first_row[k]]
                    duplicates.append({"row": number, "original": first_number,
                                       "changed_columns": changed})
                    rejected.append([number, "duplicate"])
                    continue
                seen[identity] = (number, {k: canonical(k) for k in schema})
                valid.append(row)
    except csv.Error as exc:
        raise ValueError("Malformed CSV") from exc
    totals = {}
    for field, kind in schema.items():
        if kind in ("decimal", "int"):
            numbers = [str(row[field]) for row in valid]
            with localcontext() as ctx:
                ctx.prec = 2*max(map(len, numbers), default=1) + len(str(len(numbers))) + 4
                totals[field] = format(sum(map(Decimal, numbers), Decimal(0)), "f")
    return {"accepted_totals": totals, "duplicates": duplicates, "input_rows":len(valid)+len(rejected), "accepted":valid, "rejected":rejected}


def main():
    import argparse
    import json
    from pathlib import Path

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", type=Path)
    args = parser.parse_args()
    try:
        value = json.loads(args.case.read_text(encoding="utf-8-sig"))
        if not isinstance(value, dict):
            raise ValueError("Expected a JSON object")
        print(json.dumps(run(value), ensure_ascii=False, indent=2, allow_nan=False))
    except (OSError, ValueError, TypeError, KeyError, AttributeError, IndexError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
