---
name: pagination-contract-engineer
description: "Check cursor pagination against a frozen ordered ID snapshot. Locate repeated pages, missing records and incomplete terminal conditions."
---

# Pagination Contract Engineer

Export one ordered reference snapshot and capture pages from the same filters and revision. Keep a deterministic tie-breaker such as ID in the sort key. Replace opaque cursor values with consistent local labels.

Follow each returned cursor exactly once. Compare emitted IDs with the full reference in order. Investigate the first mismatch before retrying. Reproduce at page sizes one, an exact divisor and a partial final page.

From the installed folder run `python3 scripts/tool.py examples/case.json` to learn the format. Substitute a sanitized local case and compare the relevant output fields. [Input contract and limits](README.md).
