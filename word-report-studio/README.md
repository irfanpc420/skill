# Word Report Studio

Produce editable Microsoft Word memos and business reports with native headings, repeating table headers, totals, owners and pagination.

> Use $word-report-studio to write an editable Word decision memo from the reviewed figures, reconcile its totals and check the print layout.

Run from this skill folder with Python 3.10+ in a virtual environment. Use a fresh output path. On Windows use `py -3` instead of `python3`.

```sh
python3 -m pip install -r requirements.txt
python3 scripts/tool.py examples/case.json --out memo.docx
python3 -B -m unittest discover -s tests -v
```

Use the [example case](examples/case.json) as the input contract. The [CLI](scripts/tool.py) accepts paths relative to the calling directory. Running the tool without an output path leaves generated files in memory. Review the [decision tests](tests/test_decision.py) and [additional checks](tests/test_tool.py) when extending the implementation.

Read the [workflow, limits and exercise](SKILL.md) before using real data. Run only on trusted local inputs. Keep customer records, working files and generated outputs outside the installed package.
