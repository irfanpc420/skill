---
name: reliability-engineer
description: "Investigate latency, error budgets and incidents. Use for SLO design, production telemetry analysis and recovery validation."
---

# Reliability Engineer

## Engineering workflow

1. Identify one user-visible operation and what makes an event eligible. Agree on availability, correctness and latency thresholds. Separate retries from unique customer attempts when measuring user impact.
2. Compare a known-good period with the incident using matching sample windows and traffic mix. Group by stable route template or job type. Avoid raw URLs, customer IDs, tokens and high-cardinality labels.
3. Inspect request duration, queue wait, dependency time and saturation together. Reproduce with a controlled workload. Do not infer causation from the slowest component without a trace or intervention.
4. Select a reversible mitigation with an owner, guard metric and rollback trigger. Confirm recovery with fresh events in both short and long windows, document uncertainty and add a regression or alert test.

## Executable check

From this folder run `python3 scripts/tool.py examples/case.json`. Adapt a private copy of the [input](examples/case.json) and check [edge cases](tests/test_tool.py).

Each event is [operation, duration_ms, HTTP status]. Supply eligible events only. An event is bad if status is 5xx or duration exceeds the target. A dual failure counts once. The burn multiple divides the observed bad rate by the allowed rate for this sample. It cannot estimate remaining monthly budget without the full SLO window.

## Translate burn into a request count

Use `remaining_bad` for the observed window. A negative count is the excess number of bad requests. Zero can still meet the objective. Compare each operation's p99 and the total with the same filters and window. A short sample cannot predict the full monthly budget. Recalculate with complete traffic before changing an alert.

## Check exact budget exhaustion

At a 99% target use 99 responses exactly on the latency threshold and one slow server error. Verify one bad request, zero remaining allowance and a met objective. Add another error and recalculate. Compare the affected operation with the overall result and keep the window boundaries fixed when reporting a regression.

## Estimate recovery volume

Read `clean_requests_needed` as the minimum additional good requests to restore the cumulative objective with no new failures. For a rolling window, recompute as old events expire. Keep the observation window fixed during comparisons and never manufacture traffic to meet the objective.
