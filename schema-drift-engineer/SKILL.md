---
name: schema-drift-engineer
description: "Compare two batches of flat JSON records for missing columns, optionality, nulls and changes of observed type before ETL."
---

# Schema Drift Engineer

Sample the same partition and extraction mode on both sides. Compare absence separately from explicit null. A boolean is not an integer category in this check. Preserve identifiers as strings.

Hold ingestion on disappeared keys, type additions or newly missing values. Inspect an added column against strict consumers. Reproduce on a full partition before changing the production contract.

From the installed folder run `python3 scripts/tool.py examples/case.json` to learn the format. Substitute a sanitized local case and compare the relevant output fields. [Input contract and limits](README.md).
