---
name: feature-flag-engineer
description: "Check exported feature flag decisions against stable buckets, exclusion lists, staged percentage increases and emergency stop policy."
---

# Feature Flag Engineer

Freeze the allocation salt and bucketing unit before comparing stages. Prefer synthetic stable IDs. Deny excluded subjects and honor the global kill switch before any percentage test.

Check the exact threshold boundary and a repeated subject across ramps. A changing bucket invalidates an apparent cohort comparison. Reconcile logged exposure separately from the decision to enable a feature.

From the installed folder run `python3 scripts/tool.py examples/case.json` to learn the format. Substitute a sanitized local case and compare the relevant output fields. [Input contract and limits](README.md).
