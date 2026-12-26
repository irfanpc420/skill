# Canary Release Engineer

Evaluate canary deployments against control traffic using absolute error limits, relative changes, sample requirements and consecutive windows.

> $canary-release-engineer Evaluate the rollout with paired windows and report the earliest stop signal, data gaps and the next operator check.

## Try it locally

Use Python 3.10+ with the standard library. On Windows replace `python3` with `py -3`. Run from this directory.

```sh
python3 scripts/tool.py examples/case.json
python3 -B -m unittest discover -s tests -v
```

Use integer start and end times in the same unit for ordered half-open intervals. Each arm reports requests and errors. Policies use fractions. A max_increase of 0.02 means two percentage points. The tool uses separate Wilson bounds with z = 1.96. It flags a breach when the candidate lower bound exceeds the ceiling or exceeds the control upper bound by more than the allowance. Clear requires both worst-case comparisons to fit. Other cases hold.

Gaps reset consecutive counts. A previous stop stays visible. The sample triggers its second breach at 180. These bounds are a screening rule. They do not provide a joint confidence guarantee under repeated checks, correlated requests or selection bias. The tool cannot deploy or roll back a service.

A successful exit indicates a completed analysis. Inspect the JSON findings before making a decision.

## Install

Copy this complete folder to `~/.agents/skills/canary-release-engineer` or the active Hermes profile's skills directory and start a fresh session.

[Agent workflow](SKILL.md) · [Input](examples/case.json) · [Source](scripts/tool.py) · [Tests](tests/test_tool.py) · [License](LICENSE)
