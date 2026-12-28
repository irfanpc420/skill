---
name: recurring-revenue-analyst
description: "Reconcile two subscription snapshots in cents, explain MRR expansion, churn and reactivation, and compute gross and net retention."
---

# Recurring Revenue Analyst

## Prepare independent controls

Agree on snapshot dates, FX basis, currency and subscription policy. Normalize recurring charges to monthly amounts upstream. Exclude one-time services, taxes and usage charges under the chosen definition. Resolve proration, discounts and pauses consistently. Use one two-decimal currency. Monthly recurring revenue cannot establish cash collected or recognized revenue.

1. Aggregate subscriptions to a stable billing account at each endpoint. Full-outer-join both snapshots. Confirm genuine absence before filling missing amounts with zero. Resolve account migrations separately. A changed key can create simultaneous false churn and acquisition.
2. Carry **paid_before** from billing history through opening. A positive opening requires 1. Zero-to-positive is reactivation for a prior payer and new for a first payer. If history is unknown, quantify that unresolved amount before attempting classification.
3. Supply **expected_accounts** for the joined universe, **expected_opening** and **expected_closing** from independent source controls. Use decimal strings such as 12.30. A one-cent difference blocks the run. Never derive controls by summing the same joined CSV under review.
4. Add new, reactivation, expansion, signed contraction and signed churn to opening. Compare to closing. Gross retention divides opening less churn and contraction magnitudes by opening. Net adds expansion to the numerator. Both exclude new and reactivated accounts and are undefined at zero opening.

## Explain the residual risk

Inspect large changes against billing evidence. Report counts alongside signed amounts and isolate pricing effects from quantity where source details allow. Endpoint comparisons hide cancellation followed by resubscription within the interval. Use an event ledger for intra-period movements. Aggregate controls can conceal offsetting mistakes. Reconcile a sample of stable accounts and migrated IDs separately.

## Run and verify

Use Python 3.10+ from this folder. On Windows use `py -3`. No external libraries or credentials are required.

```sh
python3 scripts/tool.py examples/case.json
python3 -B -m unittest discover -s tests -v
python3 scripts/tool.py ../case.json --csv ../mrr.csv --out ../result.json
```

For the third command, prepare your own [settings](examples/case.json) and [CSV](examples/mrr.csv) first. Use `account,currency,opening,closing,paid_before`. Keep account IDs as strings. Use three uppercase currency letters, nonnegative amounts with two decimal places and `0` or `1` for prior payment history.

Use a private UTF-8 export with the exact columns. Blank and padded values fail validation. Use a new output path. Invalid input returns exit code 2. A valid report can still require a hold. Inspect the JSON before acting. Keep row-level identifiers private and review small aggregate groups before sharing. See the [implementation](scripts/tool.py) and [boundary tests](tests/test_decision.py).

## Local exercise

Reconcile the closing balance. Change the first new account to a prior payer and describe which values should change.

**Expected evidence** · Closing MRR is 6060.00, up 660.00. Opening customers close at 5160.00. Reclassification moves 700.00 from new to reactivation without affecting opening-customer retention.
