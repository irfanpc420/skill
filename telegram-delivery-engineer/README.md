# Telegram Delivery Engineer

Check Telegram poll traces for duplicate handler starts, premature offset advancement and ambiguous final message retries.

> $telegram-delivery-engineer Locate a duplicate Telegram turn and separate offset progress from confirmed delivery.

## Run offline

Use Python 3.10+ from this skill folder. On Windows replace `python3` with `py -3`. The tool reads one local JSON file and prints JSON. It uses only the standard library. Exit 2 means invalid input. A successful analysis can report problems.

```sh
python3 scripts/tool.py examples/case.json
python3 -B -m unittest discover -s tests -v
```

## Decision procedure

Collect the ordered trace for one bot and one poller. Redact chat content. List the complete batch of observed update IDs, including deliberately skipped updates. IDs need not be consecutive.

1. Check and claim an update atomically under one lock. Both running and decided updates must reject stale claims.
2. Hold the offset behind the earliest undecided ID. Verify a fast second update cannot hide an unfinished first update.
3. Count handler starts separately from final sends. A missing send acknowledgement calls for reconciliation. Never infer delivery from offset advancement.

Replay with a delayed first handler and a repeated poll. Require one handler per update and no unconfirmed final retry.

## Build a case

Start with the [sample](examples/case.json). Use opaque identifiers and remove private content.

Set `telegram_batch` to the sorted unique nonnegative IDs in a closed observation window. In `delivery_events` use `kind` plus `id` for `start`, `decide`, `skip`, `send`, `confirmed` or `rejected`. Only use `rejected` for a known no-effect failure. The last three events also need a nonempty string `part` stable within an update. For `offset` supply `next` instead.

## Read the timeline

`safe_next` is the earliest undecided ID or the final observed ID plus one. Never feed it to a live poller without checking the complete durable window. A repeated fetch with no handler start is harmless and does not require an event. A confirmed final and an acknowledged update are independent. Trace delayed sends through completion even after a decision. This replay assumes complete capture and does not connect to Telegram.

Install this whole directory under the host's skills directory. Keep the [workflow](SKILL.md), scripts and examples together.
