"""Analyze events.csv using the cohort-retention-analyst contract."""
import argparse
import csv
from collections import Counter, defaultdict
from datetime import datetime, timedelta, timezone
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


FILE = "events.csv"
COLUMNS = "id user at event".split()


def instant(value):
    require(isinstance(value, str) and re.fullmatch(
        r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}(?:\.[0-9]{1,6})?(?:Z|[+-](?:[01][0-9]|2[0-3]):[0-5][0-9])", value),
        "Expected ISO timestamp with explicit UTC offset and seconds")
    return datetime.fromisoformat(value.replace("Z", "+00:00")).astimezone(timezone.utc)


def prepare(config, rows):
    stop = instant(config["until"])
    seen, users = {}, defaultdict(list)
    retries = future = reversals = 0
    for index, row in enumerate(rows, 1):
        key, user, event = row["id"], row["user"], row["event"]
        stamp = instant(row["at"])
        signature = user, stamp, event
        if key in seen:
            require(seen[key] == signature, f"Conflicting event ID at record {index}")
            retries += 1
            continue
        seen[key] = signature
        if stamp >= stop:
            future += 1
            continue
        stream = users[user]
        reversals += int(bool(stream) and stream[-1][0] > stamp)
        stream.append((stamp, event))
    require(users, "No events before the cutoff")
    ties = 0
    for stream in users.values():
        stream.sort()
        ties += sum(n > 1 for n in Counter(t for t, _ in stream).values())
    audit = dict(rows=len(rows), retries=retries, excluded=future, accepted=len(seen)-future,
                 users=len(users), tied_groups=ties, input_reversals=reversals, until=stop.isoformat())
    return stop, users, audit


def analyze(config, rows):
    fields(config, "until entry return_event days")
    entry, active, days = config["entry"], config["return_event"], config["days"]
    require(label(entry) and label(active), "Missing event names")
    require(type(days) is list and 1 <= len(days) <= 60
            and all(type(day) is int and 1 <= day <= 3650 for day in days)
            and sorted(set(days)) == days, "Use ascending unique day offsets from 1 to 3650")
    stop, users, audit = prepare(config, rows)
    sizes, counts = Counter(), Counter()
    for stream in users.values():
        first = next((t.date() for t, name in stream if name == entry), None)
        if first is None:
            continue
        sizes[first] += 1
        for offset in {(t.date()-first).days for t, name in stream if name == active}:
            if offset in days:
                counts[first, offset] += 1

    cohorts = []
    totals = {day: [0, 0] for day in days}
    for date, size in sorted(sizes.items()):
        cells = []
        for day in days:
            # A partial UTC calendar day is censored even if a return already arrived.
            if (stop.date()-date).days <= day:
                cells.append(None)
                continue
            n = counts[date, day]
            totals[day][0] += n
            totals[day][1] += size
            cells.append(n)
        cohorts.append(dict(date=date.isoformat(), size=size, returned=cells))
    summary = [dict(day=day, returned=n, eligible=d, rate=n/d if d else None)
               for day, (n, d) in totals.items()]
    return dict(audit=audit, entry=entry, return_event=active, cohorts=cohorts, summary=summary,
                no_entry=len(users)-sum(sizes.values()))


if __name__ == "__main__":
    main()
