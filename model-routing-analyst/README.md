# Model Routing Analyst

Compare low-cost and free AI routes on matched tasks using verified outcomes, retries, p95 latency and actual cost. Exclude routes with unknown prices.

> $model-routing-analyst Compare provider routes on a matched benchmark and explain which routes are eligible.

## Run offline

Use Python 3.10+ from this skill folder. On Windows replace `python3` with `py -3`. The tool reads one local JSON file and prints JSON. It uses only the standard library. Exit 2 means invalid input. A successful analysis can report problems.

```sh
python3 scripts/tool.py examples/case.json
python3 -B -m unittest discover -s tests -v
```

## Decision procedure

Give each route the same tasks, tools and retry budget. Mark success only when an independent checker confirms the requested outcome. Count every attempt, including fallbacks. A valid JSON reply does not prove a task succeeded.

Treat unknown prices as unknown. In a zero-cost run require every recorded charge to equal zero. Reject incomplete coverage and critical failures before comparing completion rates. Report sample sizes, paired wins and losses, p95 and total spend. A short offline sample cannot establish future price or availability.

## Build a case

Start with the [sample](examples/case.json). Use opaque identifiers and remove private content.

Set `benchmark_tasks` to unique IDs, `critical` to a subset, and `model_runs` to one row per route and task. Each row includes `route`, `task`, boolean `verified`, integer `attempts`, integer end-to-end `ms` and integer `micro_usd` (one millionth of a US dollar) or null. Aggregate retries and hidden fallback charges first. Include failures and timeouts. Set `budget_micro_usd` per entire route, `p95_limit_ms`, `min_success_pct` and a `baseline` route.

## Comparison

p95 uses nearest rank including failures. Only shared IDs enter paired comparisons. A route missing any task cannot be selected. Rank eligible routes by number verified, total cost, p95, retries and name. `recommended` is null when all routes fail a gate. Always enforce a fresh model price and endpoint check at runtime. Never mix live cost estimates with measured charges.

Install this whole directory under the host's skills directory. Keep the [workflow](SKILL.md), scripts and examples together.
