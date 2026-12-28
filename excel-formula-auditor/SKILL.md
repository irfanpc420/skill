---
name: excel-formula-auditor
description: "Audit Excel workbooks for overwritten formulas, copy-down drift, broken references, missing caches, errors and control-total failures."
---

# Excel Formula Auditor

Work on a read-only copy of a trusted macro-free XLSX. Keep a record of its version, the person who approved each control and the calculation engine. Never enable workbook links or macros to complete an audit. Preserve the original bytes.

## Define the audit perimeter

1. Identify the cells that drive the decision. Work backward through inputs, named ranges, totals and cross-sheet references. Separate forecast columns from actuals, subtotal rows and intentional manual overrides.
2. Create a rules file with fills and controls. A fill is one column of at most 10,001 cells, including a reviewed first formula. Sheet names are literal before the exclamation mark. Split discontinuous logic into separate spans. Keep a copy of expected values outside the workbook.
3. Run `python3 scripts/tool.py examples/model-rules.json --file model.xlsx` for the companion six-period Base model. The embedded rows in the standalone example are a simulated sheet. They lack stored formula values.
4. Classify a gap, a constant and a changed formula separately. Relative references translate from the anchor and absolute references stay fixed. Differences in formula spelling can be harmless. Confirm which branch the author intended before proposing a correction.

## Resolve evidence

A missing cached value can mean a blank result or an unevaluated formula. Recalculate a clean copy, reopen it and rerun the rules. A passing cached control may be stale. Test at least one changed driver. The link heuristic can flag structured references. Inspect names and connections independently. Array and spill regions require manual review.

The tool reports sheet names and cell coordinates without printing formulas. Controls use exact equality, so round monetary controls in the source model or define a documented independent tolerance outside this checker. A successful process can still return review=true. Report each finding, its effect on totals, the proposed repair, the retest outcome and what remained outside scope. This tool does not calculate formulas, resolve dependencies or certify an entire workbook.

## Run and verify

Run from this skill folder with Python 3.10+ in a virtual environment. Use a fresh output path. On Windows use `py -3` instead of `python3`.

```sh
python3 -m pip install -r requirements.txt
python3 scripts/tool.py examples/case.json
python3 -B -m unittest discover -s tests -v
```

Use the [example case](examples/case.json) as the input contract. The [CLI](scripts/tool.py) accepts paths relative to the calling directory. Running the tool without an output path leaves generated files in memory. Review the [decision tests](tests/test_decision.py) and [additional checks](tests/test_tool.py) when extending the implementation.

## Local exercise

Find a constant and a divergent calculation in the sales column. Repair a copy using the approved first formula.

**Expected evidence** · C3 is hardcoded and C4 uses addition. Both fill defects disappear after translation. Missing caches remain unverified.
