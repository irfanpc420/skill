---
name: inventory-ledger-auditor
description: "Replay inventory movements per SKU and reservation, detect duplicate movement IDs and find the first oversell or inconsistent closing count."
---

# Inventory Ledger Auditor

Freeze a ledger snapshot with its opening stock before replay. Order movements by the authoritative sequence. Track on-hand and reserved counts separately. Reject an oversell when it first occurs, even if a later receipt hides it.

Reconcile computed counts with independently observed closing quantities. Escalate a repeated ID with different contents. Never silently correct production balances from this replay.

From the installed folder run `python3 scripts/tool.py examples/case.json` to learn the format. Substitute a sanitized local case and compare the relevant output fields. [Input contract and limits](README.md).
