# CLI Tool Developer

Build streaming command-line utilities in Python. Use for JSONL processors, stable exit codes, pipes and automation.

[Agent workflow](SKILL.md) · [Local tool](scripts/tool.py) · [Example](examples/case.json) · [Tests](tests/test_tool.py)

## Try it

> $cli-tool-developer Create a JSONL filter for completed orders that emits only the selected fields. Test malformed input and exit codes.

Use Python 3.10+ in this folder. On Windows substitute `py -3` for `python3`. The first command reads the example and prints JSON. The second runs isolated checks.

```sh
python3 scripts/tool.py examples/case.json
python3 -B -m unittest discover -s tests -v
```

The sample JSON selects rows by exact top-level fields. For real stdin run `python3 scripts/filter_rows.py examples/case.json < records.jsonl`. The streaming CLI caps lines at 1 MiB, emits one compact JSON object per match and exits 1 on a malformed row. Previously emitted rows remain visible. Review the selected fields before sharing output.

## Adapt a stream to the next command

Use `"rename": {"id": "orderId"}` to project selected fields into a downstream schema. Renaming happens after filtering. Both the JSON sample and the streaming command reject duplicate output names before emitting rows. Filters distinguish booleans from numbers inside arrays and objects. Test the pipeline with a malformed final line and discard partial output on a nonzero exit.

## Install

Copy this entire folder to `~/.agents/skills/cli-tool-developer/` for Codex or your active Hermes profile's `skills/cli-tool-developer/`. Start a fresh session. Keep project work and generated files outside the installed skill.

[License](LICENSE)
