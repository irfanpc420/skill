---
name: agent-recovery-engineer
description: "Diagnose lost acknowledgements, repeated side effects and uncertain task resumes in AI agents. Use for durable execution, restart tests, retry policy and idempotent receivers."
---

# Agent Recovery Engineer

1. Identify the durable effect. Define one success observation outside the agent journal, such as a receipt lookup on a test receiver. Decide which requests represent the same operation. Give separate intentional requests distinct identities even when their payloads match.
2. Trace intent creation, dispatch, receiver commit, acknowledgement, local confirmation and user-visible delivery. Record which process owns each write. Reproduce the issue with inert tools. Never interrupt an actual customer transaction to obtain evidence.
3. Run the packaged crash matrix. Adapt the same interruption points to the project's real persistence adapter in an isolated test. Inject failure between commits rather than mocking the final state.
4. Implement the narrowest durable fix. Persist the operation identity and normalized request before dispatch. Bind it to the correct workspace and actor. Make receiver deduplication atomic with the mutation. Reject reusing the identity with a different payload.
5. Recover confirmed work from its stored receipt. For an uncertain dispatch, reconcile with authoritative state first. Retry only if the receiver enforces the same idempotency key or reliable evidence proves the first attempt never took effect. Preserve uncertainty when neither is possible.
6. Race two resumes in the real adapter, expire a worker lease and replay a late completion. Confirm one business effect and one truthful result. Test that a new intentional request can still succeed.

## Run and verify

Start from this skill directory with Python 3.10+. Run `python3 scripts/tool.py examples/case.json` and compare the output with [the operating notes](README.md). Inspect [the implementation](scripts/tool.py) and [boundary tests](tests/test_tool.py) before adapting the approach to a project. Keep private inputs outside the installed package.

Each trial runs in a temporary directory with an agent journal and a separate receiver database. A child process exits abruptly at one checkpoint. A fresh connection reopens both stores for each resume. The receiver's count is an independent test observation. The uncertain policy never exposes an unconfirmed receipt as a result.

| Last checkpoint | Idempotent receiver | Conservative recovery | Blind retry |
| --- | --- | --- | --- |
| Prepared | One write | One write | One write |
| Sent before receiver write | One write | Uncertain, zero writes | One write |
| Receiver committed | One write | Uncertain, one write | Two writes |
| Confirmation persisted | One write | One write | One write |

Use a nonempty subset of the three policies in the example. Set resumes between 1 and 10. The blind policy is an adverse control confined to temporary data. This exercise tests a single logical operation across process failure. It cannot establish exactly-once delivery across arbitrary external systems, disk failure or a real distributed race.

Report the user-visible outcome, the exact checks performed, the key evidence and remaining limitations. Clearly distinguish results from the fixture and results from the user's system.

## Choose a resume policy

Require every interruption in `unverified_points` to be resolved before calling a policy verified. A sent record without a receipt needs a receiver lookup using the original key. A duplicate requires reconciliation even when the final receipt matches. Repeat with the real adapter in a disposable environment before enabling automatic retries.

Run the [decision tests](tests/test_decision.py) with `python3 -B -m unittest discover -s tests -p test_decision.py -v` from this skill directory.

## Local exercise

Compare the three bundled retry policies when the receiver committed before the reply was lost.

**Expected evidence** · Show one confirmed write with receiver deduplication, two writes with blind retry and one unresolved write with the uncertain policy.
