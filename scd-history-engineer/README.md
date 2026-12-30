# SCD History Engineer

Audit slowly changing dimension type 2 history and resolve fact timestamps against valid versions before loading a warehouse.

> $scd-history-engineer Locate overlapping history intervals and ambiguous as-of joins.

## Run offline

Use Python 3.10+ from this skill folder. On Windows replace `python3` with `py -3`. The tool reads one local JSON file and prints JSON. It uses only the standard library. Exit 2 means invalid input. A successful analysis can report problems.

```sh
python3 scripts/tool.py examples/case.json
python3 -B -m unittest discover -s tests -v
```

## Build a case

Start with the [sample](examples/case.json). Use opaque identifiers and remove private content.

Each entry in `versions` has a unique `id`, business `key`, integer `start` and exclusive `end` or null for the open version. Each `facts` row needs a unique `id`, `key` and integer `at`. Use nonnegative ticks in one unit.

The sweep tracks the furthest previous end, including nested histories. Internal gaps are reported even if no fact lands inside. Inspect whether inactive periods are valid in your domain. Use a database range join for large tables.

Install this whole directory under the host's skills directory. Keep the [workflow](SKILL.md), scripts and examples together.
