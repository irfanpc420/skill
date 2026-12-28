---
name: job-queue-engineer
description: "Implement reliable background workers and retry policies. Use for duplicate deliveries, leases, backoff, poison jobs and stale acknowledgements."
---

# Job Queue Engineer

## Engineering workflow

1. Define a durable job key and separate it from an individual delivery token. List external side effects and their provider-supported idempotency rules. Decide how a worker can prove it still owns the lease.
2. Replay the failure order using the simulator. Translate claim to a single conditional update or locked transaction on the production engine. Use database time for deadlines. Require lease generation and unexpired ownership for heartbeat, release and success.
3. Write the outbox entry in the same transaction as the business change. Use a bounded retry delay with jitter in production and distinguish permanent failures. Move exhausted jobs to review with a redacted reason. Replay only after confirming the side effect.
4. Test two processes racing for a job, worker death after the side effect and a delayed acknowledgement. Monitor age of oldest runnable item, stale completions and dead-letter rate separately.

## Executable check

From this folder run `python3 scripts/tool.py examples/case.json`. Adapt a private copy of the [input](examples/case.json) and check [edge cases](tests/test_tool.py).

Each event is [second, action, key, generation]. A claim increments generation. A completion at or after the deadline is stale. The deterministic model simulates one queue with immediate lease expiry recovery and exponential delay after explicit failures. It has no persistent storage or external side effects.

## Find jobs stranded after worker loss

Pass an optional integer `as_of` at or after the last event. Compare `backlog` at that instant with the last recorded state of each job. Expired leases become ready or dead even when a worker never reports again. Inspect delayed jobs separately before adding workers. Verify that a late acknowledgement cannot commit a second business effect against the actual storage layer.

## Exercise a renewal race

Insert a generation-one renewal at timestamp 5 immediately before the second claim. The original lease expires at exactly 5. Confirm the renewal and late acknowledgement are stale. Replay with two workers on a disposable queue and prove the durable write checks the active generation inside the transaction.

## Replay scheduler wakeups

Inspect `timers` at the snapshot. Advance `as_of` to the earliest deadline and repeat with and without a just-in-time renewal. Ready work can run immediately. A lease timer only predicts expiration, so recheck the generation before acting. Dead jobs require explicit operator review.
