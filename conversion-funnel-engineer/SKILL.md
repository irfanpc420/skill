---
name: conversion-funnel-engineer
description: "Measure ordered user conversion, diagnose stage losses and completion latency, and handle reversed, retried and incomplete paths within a fixed elapsed window."
---

# Conversion Funnel Engineer

## Specify the population before ranking losses

Decide whether the question concerns users, sessions or repeated purchases. This tool counts one opportunity per observed user. Get enough lookback to establish the true first entry, or label it first observed in the extract. For a session funnel supply stable session IDs as user keys and rename the population. Keep person-level rates separate.

1. Set **steps** to 2–30 distinct, exact labels and **window_hours** to an integer between 1 and 8760. Resolve timestamp ties with the producer first.
2. Anchor on the first occurrence of step one. Later entries never restart the clock. Keep a user only when the entire window has elapsed, even if they already finished. Report pending and no-entry users separately.
3. Trace a boundary case manually. Each next match must be strictly later than the previous match and strictly earlier than entry plus the window. Other events are ignored. An early purchase cannot satisfy a later step unless another purchase occurs after its prerequisite.
4. Reconcile eligible entrants plus pending plus no-entry to unique users. Loss equals the previous count less the current count. **rate** uses the previous stage and **cumulative** uses entrants. A missing denominator gives null. Nearest-rank completion seconds include finishers only.

## Diagnose before changing the product

Compare equivalent cohorts with identical windows. Rank absolute and conditional losses separately. Check paths around the largest drop for logging changes, skipped optional screens and policy exclusions. Split by a pre-entry attribute using independently filtered exports. Keep the full history for each assigned user. Propose a measurable change with a guardrail such as successful settlement. Observed loss alone cannot establish a cause.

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

Identify the largest absolute stage loss. Shorten the window from 48 hours to one hour. Reconcile the new eligible population and completions.

**Expected evidence** · Baseline counts are 120, 96, 64 and 44. Activation loses 32. One hour makes the late visitor eligible. Seven of 121 qualify as finishers because publishes must occur before minute 60.
