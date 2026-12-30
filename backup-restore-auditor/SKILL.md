---
name: backup-restore-auditor
description: "Audit recovery drills for recovery point and time objectives, incremental backup continuity and application-level evidence."
---

# Backup Restore Auditor

Use the last consistent restored timestamp as the recovery point. Start the recovery clock at disruption and stop it when functional checks complete. Include detection, provisioning and replay time.

Verify a continuous backup chain and require a successful application read, write and reconciliation check on an isolated restore. Rehearse a missing incremental segment. Do not overwrite live data during a drill.

From the installed folder run `python3 scripts/tool.py examples/case.json` to learn the format. Substitute a sanitized local case and compare the relevant output fields. [Input contract and limits](README.md).
