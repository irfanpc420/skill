# CI Pipeline Engineer

Design build and test pipelines, explain slow jobs and model runner contention. Use for CI dependency graphs, caching decisions, test sharding and release gates.

[Workflow](SKILL.md) · [Tool](scripts/tool.py) · [Example](examples/case.json) · [Tests](tests/test_tool.py)

## Try this task

> $ci-pipeline-engineer Shorten pull request checks without removing a required test. Compare two runner counts.

Run locally from this folder with Python 3.10+ (Windows users can substitute `py -3`).

```sh
python3 scripts/tool.py examples/case.json
python3 -B -m unittest discover -s tests -v
```

Each job has a positive integer duration in seconds and a needs list. The schedule favors the longest remaining dependency chain with lexical ties. It assumes identical runners, fixed durations and no preemption. The example has independent tests competing for slots. Compare makespan against the lower bound before changing the runner count. This heuristic does not guarantee the optimal schedule.

## Install

Copy the complete folder to `~/.agents/skills/ci-pipeline-engineer/` for Codex or the active Hermes profile’s skills directory. Start a new session in your project.

[License](LICENSE)
