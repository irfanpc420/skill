# HTTP Retry Engineer

Review HTTP retry behavior for ambiguous writes, transient errors, retry budgets and server-directed backoff without sending requests.

> $http-retry-engineer Bound retries by replay safety, deadlines and Retry-After.

## Run offline

Use Python 3.10+ from this skill folder. On Windows replace `python3` with `py -3`. The tool reads one local JSON file and prints JSON. It uses only the standard library. Exit 2 means invalid input. A successful analysis can report problems.

```sh
python3 scripts/tool.py examples/case.json
python3 -B -m unittest discover -s tests -v
```

## Build a case

Start with the [sample](examples/case.json). Use opaque identifiers and remove private content.

Supply `retry_attempts` in order. Each row contains `status` (HTTP 200–599 or zero for a transport failure), `duration_ms` and optional `retry_after_ms`. Set `replay_safe` only for a read or independently verified idempotent operation.

The replay uses deterministic capped delays and assumes no other waits. `min_attempt_ms` reserves processing time. A server delay can exceed the local cap. This is a policy simulation. Normalize HTTP dates before input and confirm elapsed times against client traces.

Install this whole directory under the host's skills directory. Keep the [workflow](SKILL.md), scripts and examples together.
