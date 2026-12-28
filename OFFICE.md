# Microsoft Office workflows

[Excel model](excel-model-studio/) · [Formula audit](excel-formula-auditor/) · [Reconciliation](excel-reconciliation-engineer/) · [Power Query](power-query-engineer/) · [PowerPoint](powerpoint-story-studio/) · [Slide review](powerpoint-layout-auditor/) · [Word memo](word-report-studio/) · [Word templates](word-template-engineer/)

Use Python 3.10 or newer in a virtual environment from a trusted checkout. These tools create local Office files. No Microsoft login, API key, paid AI service or desktop automation is needed for the default run. The optional print check needs LibreOffice on PATH. Run the M function separately in Excel or Power BI.

## Quick start

```sh
python3 -m pip install -r requirements-office.txt
python3 office.py --out ../workshop-review
python3 hub.py drill --pack office --check
```

On Windows use `py -3` for the Python launcher and a writable output path. Use a fresh directory for each run. Install the standalone packages for Codex with `python3 hub.py install --pack office --to ~/.agents/skills`, or point the destination at the skills directory used by your host. The combined runner lives at the repository root. Keep the checkout when using it.

### What to inspect

| Output | Acceptance check |
| --- | --- |
| model.xlsx | Four sheets, editable assumptions, a scenario dropdown, formulas, a chart and a two-way sensitivity table |
| brief.json | The generated operating profit and plan for each period, in whole units |
| review.pptx | A decision slide, an editable chart, paginated data tables and actions with speaker notes |
| memo.docx | A Word memo with native headings, tables, page fields and owners |
| rules.json | Expected formula ranges and generated control totals for a repeat audit |
| checks.json | Saved workbook, chart and table comparisons, geometry findings and recalculation count when requested |

The sample uses fictional workshop volumes. The base forecast is 778 seats against a plan of 805. At 75 per seat after variable cost, the 27-seat gap accounts for a 2,025 shortfall. Subtract six fixed charges of 9,000 from 778 × 75 to obtain 4,350. The plan is 6,375. These independent checks matter because the three outputs share a source and can agree even when an input is wrong.

Run `python3 office.py --render --out ../print-review` to export three PDF proofs and compare each cached Excel formula with a separate LibreOffice recalculation. Open every proof. Check font substitution, page breaks, slide wrapping, axis labels, negative amounts and the action register. The structural checks cannot judge the business explanation or detect every text overflow.

## Adapt the workflow

Copy the [model](excel-model-studio/examples/case.json) and [commentary](powerpoint-story-studio/examples/commentary.json) outside the checkout. Provide your own source, period labels, currency, drivers, scenario, decision, context, owners and dates. Use whole amounts with a common period length. Supply both files for a custom report.

```sh
python3 office.py --model ../inputs/model.json --commentary ../inputs/commentary.json --out ../review-v2
python3 hub.py run excel-formula-auditor ../review-v2/rules.json --file ../review-v2/model.xlsx
python3 hub.py run powerpoint-layout-auditor ../review-v2/rules.json --file ../review-v2/review.pptx
```

The runner stages outputs in a temporary directory and moves them into the requested folder after the checks pass. It reopens the files and checks source periods, summary totals, chart categories and values, PowerPoint detail rows and the Word totals. The brief is a snapshot. Editing an Excel cell cannot refresh the downstream deck or memo. Rebuild and reconcile after a change. For a failed build, run the skills separately in a private working directory to inspect any findings.

## Other workflows

```sh
python3 hub.py run excel-reconciliation-engineer excel-reconciliation-engineer/examples/case.json --out ../ledger.xlsx
python3 hub.py run power-query-engineer power-query-engineer/examples/case.json --out ../combine.pq
python3 hub.py run word-template-engineer word-template-engineer/examples/case.json --out ../letter.docx
```

For real ledgers supply `--left bank.csv --right ledger.csv` with id and amount columns. For M compilation put the declared CSV files beside the case. For Word supply a trusted `--file template.docx` with literal double-brace fields. The skill folders include contracts, limitations, examples and regression tests. Keep all personal and financial inputs private. Do not enable macros or unapproved external links. Confirm recipients and review the final files before distribution.
