---
name: power-query-engineer
description: "Prepare repeatable Excel or Power BI CSV imports with Power Query M, local schema checks, column alignment, provenance and composite keys."
---

# Power Query Engineer

Treat a refresh as a data contract. Identify the source owner, agreed column names, expected record grain and one stable business key. Distinguish formatting errors from real missing values. Work with an explicit allowlist of trusted local CSVs.

## Build the import

1. Place a JSON case beside the UTF-8 input files. Specify plain CSV basenames, the ordered columns and one or more text key fields. IDs stay text so leading zeroes survive. Supported types are text, integer, decimal and date. Dates use YYYY-MM-DD and numbers use a decimal point. Each source must contain at least one record.
2. Run preflight. Column order may vary. Missing or extra headers, duplicate keys across files, empty or padded fields, invalid types and links fail locally. Inspect the source causing the failure and resolve upstream. Do not drop records to make refresh succeed.
3. Open a blank query in the Excel or Power BI Power Query editor. Paste the reviewed contents of combine.pq into Advanced Editor and name the function CombineFiles. Invoke it with a folder text value ending in the platform directory separator. The function appends each approved file name and records SourceFile.
4. Review the source privacy settings and choose the approved load destination. Verify the first and last record from each source, recompute key uniqueness, compare per-file counts and inspect conversion errors. Repeat refresh on unchanged inputs and compare the resulting business keys and sums.

## Operational limits

The local checks use stricter numeric and date syntax than M coercion. Rerun them whenever files change. The generated M uses en-US conversion and floating numbers for decimal measures. For accounting, choose fixed decimals or integer minor units after checking precision. Confirm locale, folder access and scheduled refresh separately in the actual host. Report whether M was generated, evaluated or refreshed. A local preflight alone cannot verify the host.

## Run and verify

Run from this skill folder with Python 3.10+ in a virtual environment. Use a fresh output path. On Windows use `py -3` instead of `python3`.

```sh
python3 scripts/tool.py examples/case.json --out combine.pq
python3 -B -m unittest discover -s tests -v
```

Use the [example case](examples/case.json) as the input contract. The [CLI](scripts/tool.py) accepts paths relative to the calling directory. Running the tool without an output path leaves generated files in memory. Review the [decision tests](tests/test_decision.py) and [additional checks](tests/test_tool.py) when extending the implementation.

## Local exercise

Combine the two differently ordered CSV files. Duplicate the north invoice in the south file in a temporary copy.

**Expected evidence** · The clean inputs give two text invoice IDs. The modified copy fails before M export. Check SourceFile and the typed column list.
