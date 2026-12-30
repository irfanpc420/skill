---
name: effect-journal-auditor
description: "Audit recorded agent writes and receipts across restarts. Find unresolved sends, repeated dispatch, changed payloads and stale browser observations."
---

# Effect Journal Auditor

Check the journal before retry. A send without a receipt needs a receiver lookup. If confirmed, return the saved receipt. After a restart take a fresh page observation before using a target.

Run `python3 scripts/tool.py CASE.json` on a local export. See [fields and checks](README.md).
