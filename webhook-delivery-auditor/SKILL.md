---
name: webhook-delivery-auditor
description: "Reconstruct entity versions from saved webhook deliveries, classify duplicates and find missing changes before projections are rebuilt."
---

# Webhook Delivery Auditor

Partition by producer and entity. Compare immutable event IDs before sequence numbers. An exact redelivery can be ignored. A reused ID with changed contents or a competing event for one version requires review.

Advance each projection only across a contiguous sequence. Keep out-of-order arrivals buffered. Reconcile gaps with an authoritative export before replay. Never issue a live webhook from this audit.

From the installed folder run `python3 scripts/tool.py examples/case.json` to learn the format. Substitute a sanitized local case and compare the relevant output fields. [Input contract and limits](README.md).
