# A/B Test Analyst

Assess fixed-horizon experiments with a binary outcome, a sample ratio check, a Newcombe confidence interval and a predeclared practical threshold.

[Agent workflow](SKILL.md) · [Try the exercise](SKILL.md#local-exercise)

## Run and verify

Use Python 3.10+ from this folder. On Windows use `py -3`. No external libraries or credentials are required.

```sh
python3 scripts/tool.py examples/case.json
python3 -B -m unittest discover -s tests -v
python3 scripts/tool.py ../case.json --csv ../experiment.csv --out ../result.json
```

For the third command, prepare your own [settings](examples/case.json) and [CSV](examples/experiment.csv) first. Use `unit,arm,converted`. Preserve randomization IDs as strings. Use exactly `control` or `treatment` and `0` or `1`. Supply one row per assigned unit including nonconverters. Missing outcomes require investigation.

Use a private UTF-8 export with the exact columns. Blank and padded values fail validation. Use a new output path. Invalid input returns exit code 2. A valid report can still require a hold. Inspect the JSON before acting. Keep row-level identifiers private and review small aggregate groups before sharing. See the [implementation](scripts/tool.py) and [boundary tests](tests/test_decision.py).

## Sample check

Lift is 15 points with a 95% interval about 5.51 to 24.11. The first threshold clears, the second is inconclusive and the changed allocation triggers a hold.
