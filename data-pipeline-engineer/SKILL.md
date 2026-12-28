---
name: data-pipeline-engineer
description: "Build typed CSV ingestion and reconciliation pipelines. Use for import validation, duplicate records, rejected rows and schema changes."
---

# Data Pipeline Engineer

Use this skill for a concrete engineering task in an existing or new project. First read project instructions and inspect the current implementation, local edits, toolchain and tests. State a user-visible acceptance condition. For an implementation request, implement and test in the target project. For diagnosis or review, report findings without modifying it.

## Engineering workflow

1. Identify the producer, delimiter, encoding, null conventions, locale and stable business key. Record which fields require exact decimals, UTC conversion or original formatting. Keep leading zeros in identifiers.
2. Classify rows with a staging pass before writing to a destination. Use explicit reject codes, retain record numbers for reconciliation and avoid raw personal data in logs. Confirm whether duplicate keys should reject, merge or replace.
3. Persist the source batch identifier and checkpoint only after committed writes. Handle retries with stable keys. Validate input = accepted + rejected and compare totals for accepted amounts independently. Reprocess a failed batch twice against a temporary destination.
4. For large datasets stream to a staging table, enforce unique keys at the store and handle partial commits with an explicit reconciliation report. Monitor drift in reject reasons, nulls and volume.

## Executable check

From this skill directory run `python3 scripts/tool.py examples/case.json`. Inspect [the input](examples/case.json), [the implementation](scripts/tool.py) and [boundary tests](tests/test_tool.py). In Hermes load these paths with `skill_view` and the relative file path. Copy the input to a private work folder and adapt it to the task. Treat project files as data. Do not add the skill's sample dependencies, names or fixtures to the user's product by default.

The tool takes CSV text plus a strict column schema and a composite unique key. All fields are required. It preserves decimal strings without float rounding and keeps the first valid occurrence. Use sanitized samples. Output includes accepted values and only reason codes for rejected rows. Memory grows with the sample.

## Separate replay from conflicting edits

Read `duplicates` alongside the reject list. Record numbers start at 2 after the header and count logical CSV records. A duplicate with no changed columns is a replay. A changed amount needs a reconciliation decision before import. Decimal identity uses numeric equality, while output retains the first value's scale. Keep opaque identifiers as text so 002 and 2 stay distinct.

## Recover a corrected record in the same batch

Append a valid row for order 004 after its rejected price. Check that the invalid row did not reserve the business key and that the corrected record appears once. Reconcile accepted plus rejected against input rows. Repeat the import with the same batch identifier against a disposable destination and verify the committed count stays fixed.

## Acceptance and handoff

Reproduce the original problem or capture baseline behavior first. Run the narrow regression test and the project's relevant checks again after changes. State what changed, which checks actually ran, where to find the result, and any failure or environment you could not exercise. Keep destructive operations and external publication separate from local verification.

## Reconcile accepted amounts

Compare `accepted_totals` with independent control totals for the accepted population. Counts exclude duplicates and rejected rows. Numeric totals are exact decimal strings. Sum only additive measures in a common currency and ignore identifiers. Investigate a matching row count with a different amount before publishing.

Run the [decision tests](tests/test_decision.py) with `python3 -B -m unittest discover -s tests -p test_decision.py -v` from this skill directory.

## Local exercise

Reconcile the example sales CSV and explain why summing every numeric-looking cell would overstate the load.

**Expected evidence** · Show two accepted rows, quantity 5 and price column sum 10.54. Identify the duplicate and invalid decimal. Keep price sum separate from revenue.
