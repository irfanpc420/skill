---
name: word-report-studio
description: "Produce editable Microsoft Word memos and business reports with native headings, repeating table headers, totals, owners and pagination."
---

# Word Report Studio

Determine what readers must decide and which facts must stay traceable to a source. Use native Word heading styles, paragraphs, tables, section headers and fields. For a supplied document preserve its styles, citations, tracked changes and layout in a separate copy. The bundled generator creates a new A4 decision memo.

## Compose

1. Use the complete example or [commentary](examples/commentary.json) plus `--brief brief.json`. Numeric data must agree when both files supply it. Keep historical facts separate from projections. Check that the decision, dates, owners and explanatory claims fit this version of the figures.
2. Open with the signed gap, the period context and the question. Put the main action near the decision. Show forecast, plan and variance in one currency. Round only after reconciliation. The input uses whole units and two to twelve periods.
3. Use a native table with a repeating header row. Keep rows together and give the owner and due date distinct columns. Above six periods or two actions the financial detail moves to a new page. This pagination rule is a starting point for the sample fonts.
4. For a longer document, separate sections with heading levels and use automatic cross-references. Update fields in the target editor before distribution. Review navigation pane order, page number fields and print margins.

## Verify

Compare the signed row totals to the source independently. Check the worst and best periods against the narrative and verify names and dates with the action register. Reopen the file, render every page and inspect repeated headers, bottom-of-page headings, broken rows and page count. An empty or extra page is a layout defect to investigate. Deliver the editable memo with the source name and disclose any field or print check still outstanding. A changed workbook requires a new reviewed extract.

## Run and verify

Run from this skill folder with Python 3.10+ in a virtual environment. Use a fresh output path. On Windows use `py -3` instead of `python3`.

```sh
python3 -m pip install -r requirements.txt
python3 scripts/tool.py examples/case.json --out memo.docx
python3 -B -m unittest discover -s tests -v
```

Use the [example case](examples/case.json) as the input contract. The [CLI](scripts/tool.py) accepts paths relative to the calling directory. Running the tool without an output path leaves generated files in memory. Review the [decision tests](tests/test_decision.py) and [additional checks](tests/test_tool.py) when extending the implementation.

## Local exercise

Turn the example into a memo. Add a seventh period and verify the appendix transition.

**Expected evidence** · The original total row shows 4350, 6375 and -2025. The expanded document moves figures to a new page and repeats column headings.
