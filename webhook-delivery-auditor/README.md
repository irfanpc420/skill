# Webhook Delivery Auditor

Reconstruct entity versions from saved webhook deliveries, classify duplicates and find missing changes before projections are rebuilt.

> $webhook-delivery-auditor Distinguish repeated events from conflicting versions and gaps.

## Run offline

Use Python 3.10+ from this skill folder. On Windows replace `python3` with `py -3`. The tool reads one local JSON file and prints JSON. It uses only the standard library. Exit 2 means invalid input. A successful analysis can report problems.

```sh
python3 scripts/tool.py examples/case.json
python3 -B -m unittest discover -s tests -v
```

## Build a case

Start with the [sample](examples/case.json). Use opaque identifiers and remove private content.

Declare `initial_versions` per entity for a single producer. Each ordered `webhook_events` entry includes `id`, `entity`, `version` and an opaque `payload` label. Versions start at one and advance by exactly one for each change.

The result reports first-seen candidates and compressed missing ranges. A stale event at or below the input watermark lacks comparable payload evidence. Conflicts invalidate automatic promotion even if a projected watermark is shown.

Install this whole directory under the host's skills directory. Keep the [workflow](SKILL.md), scripts and examples together.
