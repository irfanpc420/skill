---
name: agent-routing-engineer
description: "Replay a labeled tool exposure matrix. Diagnose unwanted Live Browser routing, disabled adapters, negated requests and regressions by language."
---

# Agent Routing Engineer

Only expose permitted tools. Keep regular tools usable when browsing is forbidden or mentioned in a quote. If the requested adapter is offline, report it. Compare missing and unexpected names by language.

Run `python3 scripts/tool.py CASE.json` on a local export. See [fields and checks](README.md).
