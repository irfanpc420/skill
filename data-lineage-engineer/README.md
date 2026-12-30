# Data Lineage Engineer

Trace data lineage through SQL models and dashboards, locate affected owners and isolate cyclic dependencies before a backfill.

> $data-lineage-engineer Trace changed datasets to downstream reports and owners.

## Run offline

Use Python 3.10+ from this skill folder. On Windows replace `python3` with `py -3`. The tool reads one local JSON file and prints JSON. It uses only the standard library. Exit 2 means invalid input. A successful analysis can report problems.

```sh
python3 scripts/tool.py examples/case.json
python3 -B -m unittest discover -s tests -v
```

## Build a case

Start with the [sample](examples/case.json). Use opaque identifiers and remove private content.

Each `datasets` row has an `id`, `owner` and list of upstream `inputs`. `changed` must be a nonempty subset of declared IDs. Stages cover affected nodes only. Independent work in a stage may still share a warehouse capacity limit.

The cycle check applies to the whole declared graph. Lineage is only as current as the supplied export. Dynamic SQL and manual extracts may require additional edges.

Install this whole directory under the host's skills directory. Keep the [workflow](SKILL.md), scripts and examples together.
