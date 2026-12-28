---
name: cohort-retention-analyst
description: "Build UTC day retention matrices, handle incomplete cohorts and estimate weighted return rates from deduplicated activity logs."
---

# Cohort Retention Analyst

## Define what qualifies as a return

Choose an acquisition event and a meaningful active event. State the behavior in plain language, for example a person who signed up and edited a document on UTC day seven. Use stable keys across devices and sufficient history to identify first acquisition. A repeat signup does not reset the cohort.

1. Set **entry**, **return_event** and a strictly increasing **days** list of 1–60 positive integer offsets up to 3650. Entry and return may be the same event. Day zero is excluded. Activity at 00:01 after a 23:59 entry counts as day one across a UTC midnight.
2. Each row groups the UTC date of first observed entry. Each cell counts distinct users with a qualifying event on that exact date offset. Users may return on multiple days. Answer cumulative return or survival questions separately.
3. A cell becomes observable only when its entire target day ends at or before the exclusive watermark. Even an early return in a partial day stays pending. Null denotes pending, while zero means fully observed without a return.
4. For each column sum returns across mature rows and divide by combined mature cohort sizes. Verify the denominator against the acquisition export. Then restrict all columns to the oldest common mature cohorts and recompute. A different conclusion suggests composition effects.

## Escalate missingness

Check clock offsets, identity merges, sparse cohorts and telemetry outages. A confirmed outage on a return day invalidates its rate even after the calendar day closes. Recover the partition or disclose the gap and exclude the affected cohorts in a separately labeled run. Never silently fill a gap with zero. For a business timezone with daylight saving, rebuild the grouping with a timezone-aware calendar.

## Run and verify

Use Python 3.10+ from this folder. On Windows use `py -3`. No external libraries or credentials are required.

```sh
python3 scripts/tool.py examples/case.json
python3 -B -m unittest discover -s tests -v
python3 scripts/tool.py ../case.json --csv ../events.csv --out ../result.json
```

For the third command, prepare your own [settings](examples/case.json) and [CSV](examples/events.csv) first. Use `id,user,at,event`. Keep IDs as strings. A globally unique event ID can repeat only with the same user, UTC instant and event. Use timestamps like `2026-04-02T09:10:00+06:00`. Set `until` to an exclusive instant. Future rows are validated and counted separately. Check `audit` for ties and input order before interpreting the results.

Use a private UTF-8 export with the exact columns. Blank and padded values fail validation. Use a new output path. Invalid input returns exit code 2. A valid report can still require a hold. Inspect the JSON before acting. Keep row-level identifiers private and review small aggregate groups before sharing. See the [implementation](scripts/tool.py) and [boundary tests](tests/test_decision.py).

## Local exercise

Reconcile day 7 and day 14. Add a second edit for one existing returning user on the same day under a new event ID.

**Expected evidence** · Day 7 has 19 of 56 eligible. Day 14 has no eligible users and its rate is null. The additional edit changes event totals but leaves the return count unchanged.
