---
name: telegram-delivery-engineer
description: "Check Telegram poll traces for duplicate handler starts, premature offset advancement and ambiguous final message retries."
---

# Telegram Delivery Engineer

Advance the offset only past finished updates. Keep the first unfinished ID as the next offset. Reject duplicate claims under the same lock, including finished IDs. Check send receipts independently.

Run `python3 scripts/tool.py CASE.json` on a local export. See [fields and checks](README.md).
