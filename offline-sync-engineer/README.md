# Offline Sync Engineer

Build local-first sync flows with durable edits, three-way merge, tombstones and recoverable conflicts. Use when reconnecting loses work or concurrent changes overwrite records.

[Workflow](SKILL.md) · [Tool](scripts/tool.py) · [Example](examples/case.json) · [Tests](tests/test_tool.py)

## Try this task

> $offline-sync-engineer Make draft edits survive a restart and reconcile two offline edits to the same task.

Run locally from this folder with Python 3.10+ (Windows users can substitute `py -3`).

```sh
python3 scripts/tool.py examples/case.json
python3 -B -m unittest discover -s tests -v
```

Supply three JSON objects for one record. Nested objects merge by key. Arrays are atomic. Conflict paths use JSON Pointer escaping. A conflict withholds the merged document and returns affected paths only. In the sample both sides changed the same title. Resolve it deliberately and rerun with the same base before attempting a conditional write.

For your own files, replace these paths.

```sh
python3 scripts/tool.py --files base.json local.json remote.json
```

## Install

Copy the complete folder to `~/.agents/skills/offline-sync-engineer/` for Codex or the active Hermes profile’s skills directory. Start a new session in your project.

[License](LICENSE)
