---
name: context-budget-engineer
description: "Fit multi-turn agent context into a measured token limit without splitting tool exchanges or losing required evidence. Plan compaction with explicit dependencies."
---

# Context Budget Engineer

Reserve space for the answer. Keep active work, latest instructions and policy. Treat each tool call and all its replies as one block. Stop if mandatory content cannot fit. Verify the final token count.

Run `python3 scripts/tool.py CASE.json` on a local export. See [fields and checks](README.md).
