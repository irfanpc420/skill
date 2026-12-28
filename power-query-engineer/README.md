# Power Query Engineer

Prepare repeatable Excel or Power BI CSV imports with Power Query M, local schema checks, column alignment, provenance and composite keys.

> Use $power-query-engineer to compile a refreshable Power Query import from my local CSV schema, check types and prove duplicate keys stop the load.

Run from this skill folder with Python 3.10+ in a virtual environment. Use a fresh output path. On Windows use `py -3` instead of `python3`.

```sh
python3 scripts/tool.py examples/case.json --out combine.pq
python3 -B -m unittest discover -s tests -v
```

Use the [example case](examples/case.json) as the input contract. The [CLI](scripts/tool.py) accepts paths relative to the calling directory. Running the tool without an output path leaves generated files in memory. Review the [decision tests](tests/test_decision.py) and [additional checks](tests/test_tool.py) when extending the implementation.

Read the [workflow, limits and exercise](SKILL.md) before using real data. Run only on trusted local inputs. Keep customer records, working files and generated outputs outside the installed package.
