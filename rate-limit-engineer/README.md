# Rate Limit Engineer

Simulate multi-tenant API admission, burst capacity and retry delays under a global and a per-tenant quota.

> $rate-limit-engineer Replay shared and per-tenant token buckets with exact refill.

## Run offline

Use Python 3.10+ from this skill folder. On Windows replace `python3` with `py -3`. The tool reads one local JSON file and prints JSON. It uses only the standard library. Exit 2 means invalid input. A successful analysis can report problems.

```sh
python3 scripts/tool.py examples/case.json
python3 -B -m unittest discover -s tests -v
```

## Build a case

Start with the [sample](examples/case.json). Use opaque identifiers and remove private content.

Supply integer `capacity` and `per_second` in both `global_bucket` and `tenant_bucket`. `arrivals` rows have `tenant`, `ms` and positive integer `cost`. Both buckets start full. Inputs in the same millisecond retain file order.

The evaluator uses integer thousandths of a token. A null retry time on denial means the cost exceeds burst capacity. A delay is a lower bound. This estimates admission under serialized events without coordinating distributed clocks.

Install this whole directory under the host's skills directory. Keep the [workflow](SKILL.md), scripts and examples together.
