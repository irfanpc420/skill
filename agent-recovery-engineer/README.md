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

## Install

Keep the folder intact. Use `~/.agents/skills/agent-recovery-engineer` for Codex, `~/.claude/skills/agent-recovery-engineer` for Claude Code or the active Hermes profile's skills directory. In other agents with file and terminal access, open this directory and ask the agent to follow SKILL.md. Run private captures in your own workspace.

[Agent instructions](SKILL.md) · [Crash matrix](examples/case.json) · [Tool](scripts/tool.py) · [Tests](tests/test_tool.py) · [License](LICENSE)
