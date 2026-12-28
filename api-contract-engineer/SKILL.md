---
name: api-contract-engineer
description: "Review OpenAPI changes and implement compatible HTTP APIs. Use for evolving JSON contracts, schema diffs, status codes and consumer migrations."
---

# API Contract Engineer

Run `python3 scripts/tool.py pair.json` here with two OpenAPI 3 documents under `before` and `after`. Inspect `breaking` and every review finding.

- Inputs narrow when a required field appears or an enum shrinks. Replay an old request without the new field.
- Outputs weaken when required becomes optional. Decode a reply missing that field with the old client.
- Resolve local references in each version. Operation parameters override path parameters by location and name. Check authorization separately even with zero detected breaks.

Report the method, route, failing example and migration test. See [scope and limits](README.md) for composition, recursion and external refs.
