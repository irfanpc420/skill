---
name: data-lineage-engineer
description: "Trace data lineage through SQL models and dashboards, locate affected owners and isolate cyclic dependencies before a backfill."
---

# Data Lineage Engineer

Collect materialized inputs, views and published reports at one revision. Trace each changed input to its downstream consumers. Use a shortest path to explain impact but include all upstream dependencies when ordering a rebuild.

Block a cyclic plan. Check external inputs independently before starting the first stage. Confirm each affected owner's output totals before publishing.

From the installed folder run `python3 scripts/tool.py examples/case.json` to learn the format. Substitute a sanitized local case and compare the relevant output fields. [Input contract and limits](README.md).
