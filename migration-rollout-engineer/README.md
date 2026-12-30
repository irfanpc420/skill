# Migration Rollout Engineer

Plan expand and contract migrations with old and new application revisions. Verify required fields and dual-write coverage at every rollout stage.

> $migration-rollout-engineer Check mixed-version reads, writes and rollback compatibility.

## Run offline

Use Python 3.10+ from this skill folder. On Windows replace `python3` with `py -3`. The tool reads one local JSON file and prints JSON. It uses only the standard library. Exit 2 means invalid input. A successful analysis can report problems.

```sh
python3 scripts/tool.py examples/case.json
python3 -B -m unittest discover -s tests -v
```

## Build a case

Start with the [sample](examples/case.json). Use opaque identifiers and remove private content.

In `revisions`, map version IDs to unique `reads` and `writes` field lists for one record type. For each `rollout_stages` row declare an `id`, all `columns`, the `backfilled` subset, the `live` versions, and reserved `rollback` readers and writers.

A rollback reader is checked against current writes and its own writes. A reserved writer need not serve the current live readers after a full rollback. Stage assertions are snapshots. This tool cannot validate SQL locks, defaults, transformations or data values.

Install this whole directory under the host's skills directory. Keep the [workflow](SKILL.md), scripts and examples together.
