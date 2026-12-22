# Job Queue Engineer

Implement reliable background workers and retry policies. Use for duplicate deliveries, leases, backoff, poison jobs and stale acknowledgements.

[Agent workflow](SKILL.md) · [Local tool](scripts/tool.py) · [Example](examples/case.json) · [Tests](tests/test_tool.py)

## Try it

> $job-queue-engineer Reproduce a worker crash during a lease, reject its stale completion and cap retries.

Use Python 3.10+ in this folder. On Windows substitute `py -3` for `python3`. The first command reads the example and prints JSON. The second runs isolated checks.

```sh
python3 scripts/tool.py examples/case.json
python3 -B -m unittest discover -s tests -v
```

Each event is [second, action, key, generation]. A claim increments generation. A completion at or after the deadline is stale. The deterministic model simulates one queue with immediate lease expiry recovery and exponential delay after explicit failures. It has no persistent storage or external side effects.

## Install

Copy this entire folder to `~/.agents/skills/job-queue-engineer/` for Codex or your active Hermes profile's `skills/job-queue-engineer/`. Start a fresh session. Keep project work and generated files outside the installed skill.

[License](LICENSE)
