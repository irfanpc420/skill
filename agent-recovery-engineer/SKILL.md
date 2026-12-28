---
name: agent-recovery-engineer
description: "Diagnose lost acknowledgements, repeated side effects and uncertain task resumes in AI agents. Use for durable execution, restart tests, retry policy and idempotent receivers."
---

# Agent Recovery Engineer

Bind each operation key to one actor, workspace and payload. Reject changed data under the same key. Use a fresh key for a new intentional request.

- Sent without confirmation → query the receiver using the original key.
- Committed → persist and return the receipt without repeating the write.
- Unknown outcome → keep it uncertain. Retry only with atomic receiver deduplication or proof of no effect.

Run `python3 scripts/tool.py examples/case.json` here on disposable data. Check `unverified_points`. Race two resumes against the test adapter and verify one write plus a truthful result. See [checkpoint tests](README.md).
