---
name: excel-model-studio
description: "Create or revise Excel forecasts, driver models, scenario comparisons, sensitivity tables and management dashboards with traceable assumptions."
---

# Excel Model Studio

Start with the business decision, the planning period, the base currency and the source of each assumption. If a workbook already exists, inventory formulas, names, tables, linked sources, hidden sheets and protected inputs. Make a scoped change to a copy using a compatible editor. This builder creates a fresh model and cannot preserve an existing workbook.

## Model design

1. Agree on a constant unit price, variable unit cost and fixed cost per period. Use one currency in whole units. Use distinct ordered labels for two to twelve comparable periods. Preserve omitted periods explicitly and resolve missing observations before modeling.
2. Put baseline volumes in units and budget volumes in plan. Scenario changes multiply the baseline only. Low, Base and High apply 85%, 100% and 115%. Round each period to a whole unit before aggregation. Revenue is volume times price. Subtract volume times unit cost and one fixed charge per period.
3. Inspect Inputs for named assumptions and the dropdown, Model for formula fills and negative variance, Review for totals and the editable chart, and Sensitivity for the price versus cost grid. The table varies each driver by ten percent with the chosen volume fixed. Its centre should equal Review B4.
4. For a user-specific model, separate inputs, intermediate calculations and presentation. Keep manual inputs visually distinct. Add units to headings and source references beside the assumptions. Use native chart series that expand with the intended range. Replace a static comparison with structured table references if the user will append periods.

## Independent controls

Open the workbook in a calculation engine and force full recalculation. Compare total profit to total forecast units times contribution less the number of periods times fixed cost. Reconcile Model column I to Review D4 and the chart to columns G and H. Check a zero-contribution case and a fractional half-unit. When a scenario changes, plan volume stays fixed. A change to price or unit cost affects both columns.

The JSON brief records the generated scenario. After manual edits, rebuild from the approved inputs or produce a new reconciled extract before using the brief in a deck. Cached formula values provide an initial preview. They cannot prove later edits have recalculated. Deliver the workbook, reconciled brief, active assumptions and unresolved sensitivities. Use a separate model for taxes, inventory timing or financing.

## Run and verify

Run from this skill folder with Python 3.10+ in a virtual environment. Use a fresh output path. On Windows use `py -3` instead of `python3`.

```sh
python3 -m pip install -r requirements.txt
python3 scripts/tool.py examples/case.json --out model.xlsx --brief brief.json
python3 -B -m unittest discover -s tests -v
```

Use the [example case](examples/case.json) as the input contract. The [CLI](scripts/tool.py) accepts paths relative to the calling directory. Running the tool without an output path leaves generated files in memory. Review the [decision tests](tests/test_decision.py) and [additional checks](tests/test_tool.py) when extending the implementation.

## Local exercise

Build a model with a fixed plan and three volume scenarios. Switch Base to High and explain which totals move.

**Expected evidence** · Base forecast is 4350 against 6375. The plan stays fixed. Confirm the sensitivity centre equals profit after recalculation.
