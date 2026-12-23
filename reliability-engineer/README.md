# Reliability Engineer

Investigate latency, error budgets and incidents. Use for SLO design, production telemetry analysis and recovery validation.

[Agent workflow](SKILL.md) · [Local tool](scripts/tool.py) · [Example](examples/case.json) · [Tests](tests/test_tool.py)

## Try it

> $reliability-engineer Find which operation consumed our error budget and separate slow requests from server failures.

Use Python 3.10+ in this folder. On Windows substitute `py -3` for `python3`. The first command reads the example and prints JSON. The second runs isolated checks.

```sh
python3 scripts/tool.py examples/case.json
python3 -B -m unittest discover -s tests -v
```

Each event is [operation, duration_ms, HTTP status]. Supply eligible events only. An event is bad if status is 5xx or duration exceeds the target. A dual failure counts once. The burn multiple divides the observed bad rate by the allowed rate for this sample. It cannot estimate remaining monthly budget without the full SLO window.

## Translate burn into a request count

Use `remaining_bad` for the observed window. A negative count is the excess number of bad requests. Zero can still meet the objective. Compare each operation's p99 and the total with the same filters and window. A short sample cannot predict the full monthly budget. Recalculate with complete traffic before changing an alert.

## Install

Copy this entire folder to `~/.agents/skills/reliability-engineer/` for Codex or your active Hermes profile's `skills/reliability-engineer/`. Start a fresh session. Keep project work and generated files outside the installed skill.

[License](LICENSE)
