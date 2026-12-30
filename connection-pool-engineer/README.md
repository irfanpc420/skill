# Connection Pool Engineer

Estimate checkout wait, timeouts and connection limits across replicas from measured request arrivals and hold times.

> $connection-pool-engineer Replay FIFO connection demand under a database-wide cap.

## Run offline

Use Python 3.10+ from this skill folder. On Windows replace `python3` with `py -3`. The tool reads one local JSON file and prints JSON. It uses only the standard library. Exit 2 means invalid input. A successful analysis can report problems.

```sh
python3 scripts/tool.py examples/case.json
python3 -B -m unittest discover -s tests -v
```

## Build a case

Start with the [sample](examples/case.json). Use opaque identifiers and remove private content.

Use `checkout_trace` with nonnegative `arrival_ms` and positive `hold_ms` for one replica in arrival order. Specify integer `pool_size`, `replicas`, `database_limit`, `reserved` and `timeout_ms`.

An exact deadline is admitted. A timed-out request holds no slot. p95 uses nearest rank among admitted requests only, so read timeout counts alongside it. Replicas share a capacity budget but are not assumed to share the same queue.

Install this whole directory under the host's skills directory. Keep the [workflow](SKILL.md), scripts and examples together.
