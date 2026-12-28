---
name: excel-reconciliation-engineer
description: "Compare bank, invoice, payment or inventory ledgers and deliver an Excel exception register with duplicate handling and control totals."
---

# Excel Reconciliation Engineer

Establish the settlement window, ledger direction, sign convention, currency and key before matching. Keep source exports immutable. Choose a stable transaction ID with an agreed leading-zero policy. If IDs repeat legitimately, establish an approved composite key upstream and preserve its mapping.

## Reconcile

1. Prepare two UTF-8 CSV files with exactly id,amount headers. Amounts are signed decimal strings with up to two fractional digits. The inline arrays use the same order. Provide both files together with `--left bank.csv --right book.csv`. Check that both use the currency in the case. The code cannot infer currencies from amounts.
2. Compare the source counts and sums with independent export control totals. The tool groups exact text IDs, retains one-based record positions including the header and sums integer cents. A repeated ID on either side is ambiguous even when net amounts agree.
3. Review missing-side records before amount differences. Check reversal pairs, posting delays, split payments and fees. A within-tolerance difference remains in the full ledger and in all control totals. Never silently write off a small difference.
4. Inspect the Exceptions sheet and Full ledger table. The signed residual is left less right. Gross difference sums absolute residuals per key and exposes offsets between IDs. Within-key offsets can disappear, so inspect every ambiguous group against the original records.

## Sign-off

Deliver a register with the reason, owner and resolution for each reviewed exception. Keep the workbook private and share aggregate counts when details are unnecessary. Repair upstream identifiers only with supporting evidence and compare both runs. No fuzzy matching, FX conversion, automatic ledger postings or deletion of duplicates occurs. The workbook is a snapshot. Rebuild for each approved extract.

## Run and verify

Run from this skill folder with Python 3.10+ in a virtual environment. Use a fresh output path. On Windows use `py -3` instead of `python3`.

```sh
python3 -m pip install -r requirements.txt
python3 scripts/tool.py examples/case.json --out reconciliation.xlsx
python3 -B -m unittest discover -s tests -v
```

Use the [example case](examples/case.json) as the input contract. The [CLI](scripts/tool.py) accepts paths relative to the calling directory. Running the tool without an output path leaves generated files in memory. Review the [decision tests](tests/test_decision.py) and [additional checks](tests/test_tool.py) when extending the implementation.

## Local exercise

Match the two example ledgers within one cent, then set tolerance to zero and compare exceptions.

**Expected evidence** · ID 004 remains ambiguous despite equal sums. ID 001 moves from tolerance to amount. The signed difference stays at -1806 cents.
