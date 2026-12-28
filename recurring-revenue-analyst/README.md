# Recurring Revenue Analyst

Reconcile two subscription snapshots in cents, explain MRR expansion, churn and reactivation, and compute gross and net retention.

[Agent workflow](SKILL.md) · [Try the exercise](SKILL.md#local-exercise)

## Run and verify

Use Python 3.10+ from this folder. On Windows use `py -3`. No external libraries or credentials are required.

```sh
python3 scripts/tool.py examples/case.json
python3 -B -m unittest discover -s tests -v
python3 scripts/tool.py ../case.json --csv ../mrr.csv --out ../result.json
```

For the third command, prepare your own [settings](examples/case.json) and [CSV](examples/mrr.csv) first. Use `account,currency,opening,closing,paid_before`. Keep account IDs as strings. Use three uppercase currency letters, nonnegative amounts with two decimal places and `0` or `1` for prior payment history.

Use a private UTF-8 export with the exact columns. Blank and padded values fail validation. Use a new output path. Invalid input returns exit code 2. A valid report can still require a hold. Inspect the JSON before acting. Keep row-level identifiers private and review small aggregate groups before sharing. See the [implementation](scripts/tool.py) and [boundary tests](tests/test_decision.py).

## Sample check

Closing MRR is 6060.00, up 660.00. Opening customers close at 5160.00. Reclassification moves 700.00 from new to reactivation without affecting opening-customer retention.
