# SQLite Migration Engineer

Rehearse SQLite migrations with rollback checks. Use for schema changes, data preservation, constraints and backward compatibility.

[Agent workflow](SKILL.md) · [Local tool](scripts/tool.py) · [Example](examples/case.json) · [Tests](tests/test_tool.py)

## Try it

> $sqlite-migration-engineer Add a nullable column, test the old writer and prove the down migration restores the rows.

Use Python 3.10+ in this folder. On Windows substitute `py -3` for `python3`. The first command reads the example and prints JSON. The second runs isolated checks.

```sh
python3 scripts/tool.py examples/case.json
python3 -B -m unittest discover -s tests -v
```

Use trusted SQL in `setup`, `up` and `down`. This tool operates in a private in-memory database with ATTACH and DETACH disabled. Checks are scalar SELECT statements and expected values. The original and restored dumps must match exactly. This detects many losses and can flag harmless schema formatting changes. It does not measure production locks or other SQL engines.

## Test writes from both app versions

Use the sample’s `write_probes` array for trusted SQL. Each entry contains a parameterized statement, its arguments and scalar checks. Each probe runs inside its own discarded savepoint on both forward passes. The second probe explicitly updates pinned. Verify compatibility of old inserts and new reads. Rehearse rollback of real post-upgrade data in a separate disposable copy because these probes intentionally leave no rows behind.

## Install

Copy this entire folder to `~/.agents/skills/sqlite-migration-engineer/` for Codex or your active Hermes profile's `skills/sqlite-migration-engineer/`. Start a fresh session. Keep project work and generated files outside the installed skill.

[License](LICENSE)
