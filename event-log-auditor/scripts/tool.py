"""Analyze events.csv using the event-log-auditor contract."""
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
    fields(config, "until events required max_gap_hours")
    events, required = config["events"], config["required"]
    for names in (events, required):
        require(type(names) is list and names and all(map(label, names))
                and len(set(names)) == len(names), "Use distinct nonempty event labels")
    require(set(required) <= set(events), "Unknown required event")
    hours = config["max_gap_hours"]
    require(type(hours) is int and 1 <= hours <= 8760, "Invalid max_gap_hours")
    stop, users, audit = prepare(config, rows)
    counts = Counter()
    times = []
    unknown = 0
    for stream in users.values():
        for stamp, event in stream:
            if event not in events:
                unknown += 1
                continue
            times.append(stamp)
            counts[event] += 1
    # Include the unobserved tail to catch a feed that stopped before the watermark.
    times.sort()
    gaps = [(end - start, start, end) for start, end in zip(times, times[1:] + [stop])]
    longest = max(gaps, default=None)
    missing = [event for event in required if not counts[event]]
    stale = not longest or longest[0] > timedelta(hours=hours)
    return dict(audit=audit, counts={k: counts[k] for k in events}, unknown=unknown,
                missing=missing, gap_limit_hours=hours, stale=stale,
                gap=None if not longest else dict(hours=longest[0].total_seconds()/3600,
                                                  start=longest[1].isoformat(), end=longest[2].isoformat()),
                status="hold" if unknown or missing or stale or audit["tied_groups"] else "ready")


if __name__ == "__main__":
    main()
