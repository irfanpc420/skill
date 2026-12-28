# Agent Recovery Engineer

Diagnose lost acknowledgements, repeated side effects and uncertain task resumes in AI agents. Use for durable execution, restart tests, retry policy and idempotent receivers.

> $agent-recovery-engineer Reproduce a crash after commit, implement durable recovery and prove the effect count after two resumes.

## Run the example

Use Python 3.10+ from this folder. On Windows use `py -3` in place of `python3`. The tool and tests use only the standard library.

```sh
python3 scripts/tool.py examples/case.json
python3 -B -m unittest discover -s tests -v
```

## How to read the result

Each trial runs in a temporary directory with an agent journal and a separate receiver database. A child process exits abruptly at one checkpoint. A fresh connection reopens both stores for each resume. The receiver's count is an independent test observation. The uncertain policy never exposes an unconfirmed receipt as a result.

| Last checkpoint | Idempotent receiver | Conservative recovery | Blind retry |
| --- | --- | --- | --- |
| Prepared | One write | One write | One write |
| Sent before receiver write | One write | Uncertain, zero writes | One write |
| Receiver committed | One write | Uncertain, one write | Two writes |
| Confirmation persisted | One write | One write | One write |

Use a nonempty subset of the three policies in the example. Set resumes between 1 and 10. The blind policy is an adverse control confined to temporary data. This exercise tests a single logical operation across process failure. It cannot establish exactly-once delivery across arbitrary external systems, disk failure or a real distributed race.

## Resume a side effect

Locate the last durable checkpoint for the operation. Keep the original actor, workspace, operation key and normalized payload together. A repeated key with a changed payload is a conflict. A new intentional request gets its own key.

| Evidence | Next action |
| --- | --- |
| Prepared, never sent | Persist intent and dispatch once |
| Sent, outcome unknown | Query the receiver by the original key. A timeout alone proves nothing |
| Receiver committed | Recover the receipt and confirm locally. Do not send a second mutation |
| Confirmation persisted, user reply interrupted | Replay the stored result only |

Retry an uncertain dispatch only with atomic receiver deduplication under the same key or authoritative proof of no effect. Without either, report uncertainty. Check receipt identity and independent effect count even after an apparently successful response.

## Prove the fix

Run `python3 scripts/tool.py examples/case.json` from this folder. Use one to ten resumes and a subset of `idempotent`, `uncertain`, `blind_retry`. Blind retry is a negative control for disposable data only. Each trial kills a worker between durable checkpoints and reopens separate SQLite stores.

Read `unverified_points` before recommending a policy. In a disposable adapter test race two resumes, expire a lease and deliver a late receipt. Require one receiver write, one truthful result and successful execution of a distinct second request. This fixture alone cannot prove exactly-once behavior on a remote service.

## Install

Keep the folder intact. Use `~/.agents/skills/agent-recovery-engineer` for Codex, `~/.claude/skills/agent-recovery-engineer` for Claude Code or the active Hermes profile's skills directory. In other agents with file and terminal access, open this directory and ask the agent to follow SKILL.md. Run private captures in your own workspace.

[Agent instructions](SKILL.md) · [Crash matrix](examples/case.json) · [Tool](scripts/tool.py) · [Tests](tests/test_tool.py) · [License](LICENSE)
