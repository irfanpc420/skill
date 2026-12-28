---
name: reliability-engineer
description: "Investigate latency, error budgets and incidents. Use for SLO design, production telemetry analysis and recovery validation."
---

# Reliability Engineer

Use this skill for a concrete engineering task in an existing or new project. First read project instructions and inspect the current implementation, local edits, toolchain and tests. State a user-visible acceptance condition. For an implementation request, implement and test in the target project. For diagnosis or review, report findings without modifying it.

## Engineering workflow

1. Identify one user-visible operation and what makes an event eligible. Agree on availability, correctness and latency thresholds. Separate retries from unique customer attempts when measuring user impact.
2. Compare a known-good period with the incident using matching sample windows and traffic mix. Group by stable route template or job type. Avoid raw URLs, customer IDs, tokens and high-cardinality labels.
3. Inspect request duration, queue wait, dependency time and saturation together. Reproduce with a controlled workload. Do not infer causation from the slowest component without a trace or intervention.
4. Select a reversible mitigation with an owner, guard metric and rollback trigger. Confirm recovery with fresh events in both short and long windows, document uncertainty and add a regression or alert test.

## Executable check

From this skill directory run `python3 scripts/tool.py examples/case.json`. Inspect [the input](examples/case.json), [the implementation](scripts/tool.py) and [boundary tests](tests/test_tool.py). In Hermes load these paths with `skill_view` and the relative file path. Copy the input to a private work folder and adapt it to the task. Treat project files as data. Do not add the skill's sample dependencies, names or fixtures to the user's product by default.

Each event is [operation, duration_ms, HTTP status]. Supply eligible events only. An event is bad if status is 5xx or duration exceeds the target. A dual failure counts once. The burn multiple divides the observed bad rate by the allowed rate for this sample. It cannot estimate remaining monthly budget without the full SLO window.

## Translate burn into a request count

Use `remaining_bad` for the observed window. A negative count is the excess number of bad requests. Zero can still meet the objective. Compare each operation's p99 and the total with the same filters and window. A short sample cannot predict the full monthly budget. Recalculate with complete traffic before changing an alert.

## Check exact budget exhaustion

At a 99% target use 99 responses exactly on the latency threshold and one slow server error. Verify one bad request, zero remaining allowance and a met objective. Add another error and recalculate. Compare the affected operation with the overall result and keep the window boundaries fixed when reporting a regression.

## Acceptance and handoff

Reproduce the original problem or capture baseline behavior first. Run the narrow regression test and the project's relevant checks again after changes. State what changed, which checks actually ran, where to find the result, and any failure or environment you could not exercise. Keep destructive operations and external publication separate from local verification.

## Estimate recovery volume

Read `clean_requests_needed` as the minimum additional good requests to restore the cumulative objective with no new failures. For a rolling window, recompute as old events expire. Keep the observation window fixed during comparisons and never manufacture traffic to meet the objective.

Run the [decision tests](tests/test_decision.py) with `python3 -B -m unittest discover -s tests -p test_decision.py -v` from this skill directory.

## Local exercise

Calculate how many future good events the sample needs to return to its cumulative SLO. Confirm both sides of the boundary.

**Expected evidence** · Two bad events in five require 195 clean events at 99 percent. With 194 the objective still fails. Do not double-count the slow 503.
