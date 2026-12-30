---
name: scd-history-engineer
description: "Audit slowly changing dimension type 2 history and resolve fact timestamps against valid versions before loading a warehouse."
---

# SCD History Engineer

Normalize effective dates to one clock. Use closed starts and open ends. Partition by business key, identify gaps and overlapping versions, then match each fact to exactly one version. A later row cannot fix a prior gap.

Quarantine ambiguous facts. Repair the source history before rerunning the join. Verify the row count and amount totals before and after loading.

From the installed folder run `python3 scripts/tool.py examples/case.json` to learn the format. Substitute a sanitized local case and compare the relevant output fields. [Input contract and limits](README.md).
