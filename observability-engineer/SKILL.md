---
name: observability-engineer
description: "Instrument services and analyze local request traces. Use to isolate uncovered latency, overlapping child spans and missing parent relationships."
---

# Observability Engineer

## Implement and verify

1. Select one slow request and a comparable healthy request in the same release. Inspect how trace context crosses HTTP, jobs and database calls. Record the sampling rule and missing spans before inferring a bottleneck.

2. Project a single trace into bounded operation names and synthetic span IDs. Normalize timestamps to milliseconds relative to a common origin. Never use user identifiers as metric labels. Mark asynchronous links separately from synchronous parent relationships.

3. Merge overlapping direct-child intervals before subtracting them. Compare the uncovered interval with application timers, pool wait and scheduling. Clipped children can mean clock skew or work continuing after the request.

4. Add spans at the unmeasured boundary and propagate context through the actual framework. Check success, cancellation, retries and exceptions. Make sure cleanup runs even on failure and logging excludes payloads.

5. Replay under consistent sampling and concurrency, then measure overhead and p95 change. Confirm trace export failures do not block user requests. Remove temporary high-volume diagnostics after verification.

## Local analysis

From this skill folder, run `python3 scripts/tool.py examples/case.json` to see the [sample](examples/case.json). Inspect the [source](scripts/tool.py) and [tests](tests/test_tool.py) when adapting the check.

Use spans with id, parent (null for root), name, start and end in milliseconds. The example contains two overlapping calls totalling 120 ms inside a 100 ms request. Coverage is 90 ms. Uncovered time can include uninstrumented waits. A trace with missing parents is partial. The tool does not compute CPU time or a distributed critical path.

## Delivery

Respect project instructions and existing edits. For implementation requests, make the change in the project, include the regression test and rerun the relevant checks. For review requests, report evidence and locations. Record before and after results, remaining uncertainty and the rollback path. Keep private inputs and generated reports outside the installed skill.

## Investigate gaps on the timeline

Read `gaps_ms` as half-open spans of parent time without direct child coverage. For the widest gap, correlate timestamps with queueing, thread scheduling and local work. Add one scoped span and replay the same request. Confirm that coverage changes while parent duration remains comparable. Missing instrumentation alone cannot diagnose CPU saturation.

## Distinguish concurrency from wall time

Use `parallel_ms` for wall time with at least two direct children active. It counts triple overlap once. Check `peak_children` for fan-out, then compare with queue or pool saturation. Span overlap alone cannot establish CPU parallelism. Touching interval endpoints count as sequential.

Run the [decision tests](tests/test_decision.py) with `python3 -B -m unittest discover -s tests -p test_decision.py -v` from this skill directory.

## Local exercise

Slide the example cache span start from 45 to 75 ms while keeping the end fixed.

**Expected evidence** · Parallel duration falls from 30 to zero. Coverage stays 90 ms and peak direct children drops from two to one.
