# Observability Engineer

Instrument services and analyze local request traces. Use to isolate uncovered latency, overlapping child spans and missing parent relationships.

[Workflow](SKILL.md) · [Tool](scripts/tool.py) · [Example](examples/case.json) · [Tests](tests/test_tool.py)

## Try this task

> $observability-engineer Explain why database and cache timings add up to more than the request and improve the trace.

Run locally from this folder with Python 3.10+ (Windows users can substitute `py -3`).

```sh
python3 scripts/tool.py examples/case.json
python3 -B -m unittest discover -s tests -v
```

Use spans with id, parent (null for root), name, start and end in milliseconds. The example contains two overlapping calls totalling 120 ms inside a 100 ms request. Coverage is 90 ms. Uncovered time can include uninstrumented waits. A trace with missing parents is partial. The tool does not compute CPU time or a distributed critical path.

## Install

Copy the complete folder to `~/.agents/skills/observability-engineer/` for Codex or the active Hermes profile’s skills directory. Start a new session in your project.

[License](LICENSE)
