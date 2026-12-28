---
name: event-log-auditor
description: "Validate tracking exports before analysis, reconcile retries and cutoffs, detect missing event types, ingestion gaps, timestamp ties and conflicting identities."
---

# Event Log Auditor

## Establish the observation boundary

Get a tracking plan and a confirmed completeness watermark from the producer. Record the export start separately. Choose the latest exclusive instant for which late arrivals have settled. Use the smallest common cutoff across producers. If devices stamp events, compare a sample to server receipts before sorting. A client queue can mimic an outage.

1. Set **events** to the case-sensitive vocabulary, **required** to the subset that must appear, and **max_gap_hours** to an integer justified by the expected cadence, including weekends. A daily batch needs a different limit from a checkout stream.
2. Freeze the baseline, then change one condition such as the cutoff. Reconcile rows to retries plus excluded unique records plus accepted unique records. Accepted equals known event counts plus unknown rows.
3. Inspect **input_reversals** per user before sorting. Reversals can come from batch arrival. **tied_groups** counts user instants shared by distinct events. Get finer timestamps or a producer sequence before inferring order. Never infer order from alphabetical labels.
4. Compare the longest interval between known observations, including the final interval to the cutoff, with the limit. No leading gap is measured. Check the first expected partition separately. A busy event can conceal a stalled low-volume stream. Rerun on each important stream with its own vocabulary and cadence.

## Respond to a hold

Unknown names, missing required names, ties and a stale feed block the combined dashboard. Conflicting IDs stop parsing even beyond the cutoff. Compare the first affected build and platform with the last healthy one. Trace one pseudonymous event from emitter to export and replay missing partitions in a staging copy. Reconcile producer totals again before publication. A ready status alone cannot establish that every visitor was tracked.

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

Move the cutoff to April 25 at midnight UTC. Determine which validation rule changes and explain how you would investigate it.

**Expected evidence** · Baseline accepts 466 observations with two retries and one excluded row. The later cutoff includes the last signup but the idle tail exceeds 48 hours. Status changes to hold.
