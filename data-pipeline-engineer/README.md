# Data Pipeline Engineer

Build typed CSV ingestion and reconciliation pipelines. Use for import validation, duplicate records, rejected rows and schema changes.

[Agent workflow](SKILL.md) · [Local tool](scripts/tool.py) · [Example](examples/case.json) · [Tests](tests/test_tool.py)

## Try it

> $data-pipeline-engineer Build a repeatable sales import. Preserve decimal values and tell me why rows were rejected.

Use Python 3.10+ in this folder. On Windows substitute `py -3` for `python3`. The first command reads the example and prints JSON. The second runs isolated checks.

```sh
python3 scripts/tool.py examples/case.json
python3 -B -m unittest discover -s tests -v
```

The tool takes CSV text plus a strict column schema and a composite unique key. All fields are required. It preserves decimal strings without float rounding and keeps the first valid occurrence. Use sanitized samples. Output includes accepted values and only reason codes for rejected rows. Memory grows with the sample.

## Separate replay from conflicting edits

Read `duplicates` alongside the reject list. Record numbers start at 2 after the header and count logical CSV records. A duplicate with no changed columns is a replay. A changed amount needs a reconciliation decision before import. Decimal identity uses numeric equality, while output retains the first value's scale. Keep opaque identifiers as text so 002 and 2 stay distinct.

## Install

Copy this entire folder to `~/.agents/skills/data-pipeline-engineer/` for Codex or your active Hermes profile's `skills/data-pipeline-engineer/`. Start a fresh session. Keep project work and generated files outside the installed skill.

[License](LICENSE)
