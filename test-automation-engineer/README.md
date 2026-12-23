# Test Automation Engineer

Design regression suites and pairwise test matrices. Use for constrained device coverage, flaky tests and test automation.

[Agent workflow](SKILL.md) · [Local tool](scripts/tool.py) · [Example](examples/case.json) · [Tests](tests/test_tool.py)

## Try it

> $test-automation-engineer Reduce my browser, device and network matrix without dropping any feasible pair. Include risk-based additions.

Use Python 3.10+ in this folder. On Windows substitute `py -3` for `python3`. The first command reads the example and prints JSON. The second runs isolated checks.

```sh
python3 scripts/tool.py examples/case.json
python3 -B -m unittest discover -s tests -v
```

Input axes are lists of distinct strings. Exclude rows with a matching partial object. A deterministic greedy algorithm covers every feasible pair after exclusions. It caps the input at 4,096 combinations and 12 axes and does not promise the smallest possible suite.

## Always reproduce the original failure

Put a complete, valid combination in the optional `pinned` array. It runs before greedy selection, contributes its pairs and appears once. Pin each confirmed production regression with a stable test identifier in the test runner. Reject a conflict with exclusions and revisit the support matrix. Pair coverage alone cannot guarantee coverage of a three-way interaction.

## Install

Copy this entire folder to `~/.agents/skills/test-automation-engineer/` for Codex or your active Hermes profile's `skills/test-automation-engineer/`. Start a fresh session. Keep project work and generated files outside the installed skill.

[License](LICENSE)
