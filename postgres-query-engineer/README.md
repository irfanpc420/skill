# PostgreSQL Query Engineer

Optimize PostgreSQL reads using local EXPLAIN JSON plans, row estimates, loops and temporary I/O. Use for slow joins, sorting, pagination or index design.

[Workflow](SKILL.md) · [Tool](scripts/tool.py) · [Example](examples/case.json) · [Tests](tests/test_tool.py)

## Try this task

> $postgres-query-engineer Find where the orders plan underestimates rows and verify the revised query returns the same IDs.

Run locally from this folder with Python 3.10+ (Windows users can substitute `py -3`).

```sh
python3 scripts/tool.py examples/case.json
python3 -B -m unittest discover -s tests -v
```

Read a single exported EXPLAIN JSON array. Rows in the output use child index paths. Estimate factors compare rows per loop, while estimated work in milliseconds multiplies actual total time by loops. The example's inner scan has a 50× row discrepancy. Nodes without execution data stay unknown. Parallel worker times can overlap and cannot be interpreted as wall time.

For your own files, replace these paths.

```sh
python3 scripts/tool.py --files plan.json
```

## Install

Copy the complete folder to `~/.agents/skills/postgres-query-engineer/` for Codex or the active Hermes profile’s skills directory. Start a new session in your project.

[License](LICENSE)
