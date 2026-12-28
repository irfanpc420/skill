---
name: ci-pipeline-engineer
description: "Design build and test pipelines, explain slow jobs and model runner contention. Use for CI dependency graphs, caching decisions, test sharding and release gates."
---

# CI Pipeline Engineer

## Implement and verify

1. Read the existing workflow, branch rules and a representative successful run. Map actual dependencies, including artifacts, setup, cold caches and required approvals. Separate time spent queued from time spent executing.

2. Build a graph from measured durations. Compare the unlimited critical path with the current runner pool. If they match, adding capacity alone cannot improve this model. If they differ, inspect queue time before changing dependencies.

3. Split long independent checks using a recent duration distribution. Keep setup overhead per shard and cap parallelism against runner limits. Key caches on platform, toolchain and lockfile. Give artifacts explicit names and lifetimes.

4. Implement the change in the project's CI format. Keep untrusted pull requests separate from publishing jobs and limit permissions. Check that failed, cancelled and skipped upstream work cannot accidentally approve a release.

5. Validate the workflow syntax, exercise cold and warm builds and compare p50 and p95 on similar changes. Demonstrate a failing shard still fails the required aggregate check.

## Local analysis

From this skill folder, run `python3 scripts/tool.py examples/case.json` to see the [sample](examples/case.json). Inspect the [source](scripts/tool.py) and [tests](tests/test_tool.py) when adapting the check.

Each job has a positive integer duration in seconds and a needs list. The schedule favors the longest remaining dependency chain with lexical ties. It assumes identical runners, fixed durations and no preemption. The example has independent tests competing for slots. Compare makespan against the lower bound before changing the runner count. This heuristic does not guarantee the optimal schedule.

## Delivery

Respect project instructions and existing edits. For implementation requests, make the change in the project, include the regression test and rerun the relevant checks. For review requests, report evidence and locations. Record before and after results, remaining uncertainty and the rollback path. Keep private inputs and generated reports outside the installed skill.

## Distinguish runner delay from dependency time

Read `queue_seconds` per job. In the sample, unit waits five seconds after build completes while publish starts immediately once all prerequisites finish. Compare the same graph with a third runner. If the critical path is unchanged, measure the browser step itself and avoid claiming that lower aggregate queue time improved end-to-end completion.

## Find competing critical paths

Inspect all jobs with zero `slack_seconds` under unlimited runners, including ties omitted from the displayed chain. Compare queue time in the constrained schedule. Shorten a zero-slack step or change capacity separately, then repeat with measured durations. The example unit job can slip 10 seconds before extending the unbounded schedule.

Run the [decision tests](tests/test_decision.py) with `python3 -B -m unittest discover -s tests -p test_decision.py -v` from this skill directory.

## Local exercise

Extend unit to 80 seconds. Explain why optimizing just browser may leave the unrestricted schedule unchanged.

**Expected evidence** · Show both tied jobs at zero slack and an unrestricted path of 130 seconds. Separate runner queueing from dependencies.
