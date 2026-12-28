---
name: ab-test-analyst
description: "Assess fixed-horizon experiments with a binary outcome, a sample ratio check, a Newcombe confidence interval and a predeclared practical threshold."
---

# A/B Test Analyst

## Confirm the design first

Retrieve the dated plan. Verify one independent randomization unit per row, one primary binary outcome, a fixed sample size, a two-sided 95% interval and a complete outcome window for both arms. Include all assigned units under their original arm. Resolve missing outcomes upstream. Stop for clustered assignments, sequential peeking, post-treatment filtering, multiple unadjusted outcomes or interference across units.

Set **planned_n** to the prespecified total, **treatment_share** to the planned allocation fraction and **min_lift_pp** to the smallest useful absolute improvement in percentage points. A move from 30% to 45% is +15 points and +50% relative. Preserve the original plan when another threshold looks more favorable.

## Read the checks in order

1. Verify counts against independent assignment logs. Repeated IDs are rejected even within one arm. A total above or below the planned horizon blocks inference.
2. Inspect **ratio_p**, the Pearson one-degree-of-freedom allocation check without continuity correction. Hold at p below 0.001 or when either expected allocation is below ten. Trace assignment loss, bot exclusions and unequal follow-up. Passing cannot establish randomness.
3. Each arm must have at least ten conversions and ten failures under this tool's conservative rule. A hold suppresses comparative inference. Keep raw counts descriptive. Seek a prespecified small-sample analysis where appropriate.
4. For eligible data, form separate Wilson bounds, then combine opposing distances in quadrature around treatment minus control using Newcombe method 10. A lower bound above the threshold gives **above_threshold**. An upper bound below zero signals **harm**. Otherwise an upper bound below the threshold gives **below_threshold**. Overlap leaves the result inconclusive.

Review safety and cost guardrails separately before rollout. Report both denominators, the interval, uncertainty from exclusions and the original stopping rule. See [Newcombe 1998](https://pubmed.ncbi.nlm.nih.gov/9595617/) for interval comparisons.

## Run and verify

Use Python 3.10+ from this folder. On Windows use `py -3`. No external libraries or credentials are required.

```sh
python3 scripts/tool.py examples/case.json
python3 -B -m unittest discover -s tests -v
python3 scripts/tool.py ../case.json --csv ../experiment.csv --out ../result.json
```

For the third command, prepare your own [settings](examples/case.json) and [CSV](examples/experiment.csv) first. Use `unit,arm,converted`. Preserve randomization IDs as strings. Use exactly `control` or `treatment` and `0` or `1`. Supply one row per assigned unit including nonconverters. Missing outcomes require investigation.

Use a private UTF-8 export with the exact columns. Blank and padded values fail validation. Use a new output path. Invalid input returns exit code 2. A valid report can still require a hold. Inspect the JSON before acting. Keep row-level identifiers private and review small aggregate groups before sharing. See the [implementation](scripts/tool.py) and [boundary tests](tests/test_decision.py).

## Local exercise

Compare the result against thresholds of 3 and 10 percentage points as a sensitivity exercise. Then change only the planned treatment share to 0.70.

**Expected evidence** · Lift is 15 points with a 95% interval about 5.51 to 24.11. The first threshold clears, the second is inconclusive and the changed allocation triggers a hold.
