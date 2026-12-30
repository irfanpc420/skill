---
name: migration-rollout-engineer
description: "Plan expand and contract migrations with old and new application revisions. Verify required fields and dual-write coverage at every rollout stage."
---

# Migration Rollout Engineer

List the fields consumed and produced by each live release. Model mixed traffic explicitly. Every active reader must see its fields in the schema, in the backfilled data and in each active writer's future writes.

Hold destructive cleanup while rollback revisions still need old columns. Replace the all-writers assumption only with evidence of a synchronous transform. Dry-run the migration and restore production-like samples separately.

From the installed folder run `python3 scripts/tool.py examples/case.json` to learn the format. Substitute a sanitized local case and compare the relevant output fields. [Input contract and limits](README.md).
