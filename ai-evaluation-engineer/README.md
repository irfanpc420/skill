# AI Evaluation Engineer

Evaluate assistant changes with paired cases and regressions. Use for comparing prompts, skill versions and model outputs with fixed rubrics.

[Agent workflow](SKILL.md) · [Local tool](scripts/tool.py) · [Example](examples/case.json) · [Tests](tests/test_tool.py)

## Try it

> $ai-evaluation-engineer Compare matched evaluation runs, find regressions and separate critical failures from average improvements.

Use Python 3.10+ in this folder. On Windows substitute `py -3` for `python3`. The first command reads the example and prints JSON. The second runs isolated checks.

```sh
python3 scripts/tool.py examples/case.json
python3 -B -m unittest discover -s tests -v
```

Each side maps the same independent case IDs to scores between 0 and 1. Set critical IDs and an optional score floor. The seeded 95% percentile interval resamples paired differences. Tiny or correlated samples cannot establish a general improvement. This tool analyzes scores you supply, without invoking a model.

## Check subgroup regressions

Inspect the sample’s `mobile` slice containing b and d. Its mean falls even though the overall mean rises. Use predefined groups for language, client and difficulty. Open the case with the lowest paired delta in each declining group and compare its execution trace. Overlapping groups share observations. Never sum their counts or interpret a small slice as a statistically reliable ranking.

## Install

Copy this entire folder to `~/.agents/skills/ai-evaluation-engineer/` for Codex or your active Hermes profile's `skills/ai-evaluation-engineer/`. Start a fresh session. Keep project work and generated files outside the installed skill.

[License](LICENSE)
