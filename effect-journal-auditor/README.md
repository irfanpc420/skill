# Effect Journal Auditor

Audit recorded agent writes and receipts across restarts. Find unresolved sends, repeated dispatch, changed payloads and stale browser observations.

> $effect-journal-auditor Trace a resumed browser task and identify which operations must wait for reconciliation.

## Run offline

Use Python 3.10+ from this skill folder. On Windows replace `python3` with `py -3`. The tool reads one local JSON file and prints JSON. It uses only the standard library. Exit 2 means invalid input. A successful analysis can report problems.

```sh
python3 scripts/tool.py examples/case.json
python3 -B -m unittest discover -s tests -v
```

## Decision procedure

Rebuild the order from a single append-only journal. Use stable operation IDs across retries. Keep read observations separate from receiver evidence.

- Persist intent before dispatch. A send with no receipt is uncertain. Reconcile with the receiver before retry, even after restart.
- A confirmed effect must return its original receipt. Flag any later dispatch for that same operation.
- Discard page observations after a restart or document change. Resolve a fresh target and verify the actual page outcome.

Stop automatic writes on unresolved effects or protocol violations. Report the earliest event index and the matching receiver evidence needed for resolution.

## Build a case

Start with the [sample](examples/case.json). Use opaque identifiers and remove private content.

Use one task per file. `journal_events` is ordered. Each `intent` carries `op` and an opaque `payload` fingerprint label. Use `dispatch` with the same pair. Record receiver `receipt` or `return` with `op` and `receipt`. A `restart` or `navigate` invalidates observations. `observe` and `reuse` use a `ref`. All identifiers are nonempty strings. Keep receipts opaque.

## Recovery decisions

The conservative contract allows a single dispatch per operation. An observed repeat is a protocol violation even if the receiver deduplicated it. A matching receipt may arrive after restart. A prepared operation with no send is listed separately. Reconcile unknown outcomes with a trusted receiver and record a receipt only when it proves the original effect. An audit cannot establish completeness of a log or recover a missing receipt.

Install this whole directory under the host's skills directory. Keep the [workflow](SKILL.md), scripts and examples together.
