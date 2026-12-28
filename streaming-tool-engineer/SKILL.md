---
name: streaming-tool-engineer
description: "Repair Chat Completions stream adapters using captured server-sent events. Use for fragmented JSON arguments, multiple choices, lost finish markers or duplicate call IDs."
---

# Streaming Tool Engineer

Run `python3 scripts/tool.py capture.sse` here for counts. Only use `--out calls.json` for a new private file containing arguments.

1. Decode UTF-8 incrementally. Buffer by request, choice and tool index. Append fragments to the matching slot and emit in index order.
2. Reject mixed completion IDs, missing finishes or absent `[DONE]` before export. Drop partial state on retry.
3. Validate final argument objects, permissions and IDs. Reconcile prior effects before dispatch. The checker never executes tools.

See [the replay contract](README.md) for provider dialects and failure tests.
