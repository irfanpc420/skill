# Excel Reconciliation Engineer

Compare bank, invoice, payment or inventory ledgers and deliver an Excel exception register with duplicate handling and control totals.

> Use $excel-reconciliation-engineer to reconcile my two exports by exact ID, isolate duplicates and give me an Excel review queue and independent control totals.

Run from this skill folder with Python 3.10+ in a virtual environment. Use a fresh output path. On Windows use `py -3` instead of `python3`.

```sh
python3 -m pip install -r requirements.txt
python3 scripts/tool.py examples/case.json --out reconciliation.xlsx
python3 -B -m unittest discover -s tests -v
```

Use the [example case](examples/case.json) as the input contract. The [CLI](scripts/tool.py) accepts paths relative to the calling directory. Running the tool without an output path leaves generated files in memory. Review the [decision tests](tests/test_decision.py) and [additional checks](tests/test_tool.py) when extending the implementation.

Read the [workflow, limits and exercise](SKILL.md) before using real data. Run only on trusted local inputs. Keep customer records, working files and generated outputs outside the installed package.
