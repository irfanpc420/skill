# Multi-Agent Scheduler

Plan parallel engineering tasks with dependencies, worker limits and conflicting file or resource reservations. Detect cycles and estimate makespan offline.

> $multi-agent-scheduler Plan a merge-safe schedule, show the longest dependency chain and test the worker limit.

## Run offline

Use Python 3.10+ from this skill folder. On Windows replace `python3` with `py -3`. The tool reads one local JSON file and prints JSON. It uses only the standard library. Exit 2 means invalid input. A successful analysis can report problems.

```sh
python3 scripts/tool.py examples/case.json
python3 -B -m unittest discover -s tests -v
```

## Decision procedure

Name every exclusive resource consistently across agents, including generated files, ports and fixtures. Add dependencies for data readiness, tests, review and integration. A resource lock prevents overlap but cannot guarantee producer order.

Schedule ready tasks with the longest remaining path first. Compare the replay with a single-worker run. Identify shared writes that still serialize the plan. Stop on cycles. Record assigned owners and revision IDs outside the estimate, then verify integration against a single candidate revision. The offline tool never launches workers.

## Build a case

Start with the [sample](examples/case.json). Use opaque identifiers and remove private content.

Supply `workers` and `agent_jobs`. Each job has a unique `id`, positive integer `seconds`, `needs` naming predecessors, and `locks` naming exclusive resources. Use the same resource name for read/write pairs that cannot safely overlap. Names are exact labels. A directory does not reserve child paths implicitly.

## Scheduling model

The replay uses half-open time intervals. It frees simultaneous completions before dispatch. Ready jobs are ordered by longest dependency tail then ID. A job blocked on a lock may be bypassed by other ready work. The lower bound combines the longest chain, work divided by capacity and the largest lock load. The heuristic makes no optimality claim. Include checkout costs and integration tests as explicit jobs. An actual executor must acquire locks atomically and retain them until the worker truly exits.

Install this whole directory under the host's skills directory. Keep the [workflow](SKILL.md), scripts and examples together.
