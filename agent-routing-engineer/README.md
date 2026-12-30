# Agent Routing Engineer

Replay a labeled tool exposure matrix. Diagnose unwanted Live Browser routing, disabled adapters, negated requests and regressions by language.

> $agent-routing-engineer Audit captured tool menus and isolate regressions on denied and quoted requests.

## Run offline

Use Python 3.10+ from this skill folder. On Windows replace `python3` with `py -3`. The tool reads one local JSON file and prints JSON. It uses only the standard library. Exit 2 means invalid input. A successful analysis can report problems.

```sh
python3 scripts/tool.py examples/case.json
python3 -B -m unittest discover -s tests -v
```

## Decision procedure

Capture the exact tool names sent to the provider before it answers. Label each request independently with allowed and required tools. A mention or a quoted example grants no permission.

1. Compare the same case before and after one routing change. Include a prohibition, a positive control, a discussion and a disabled adapter.
2. Treat any unexpected tool as a release blocker. Trace missing tools separately from unexpected exposure. On explicit Live requests without the adapter, require a visible unavailable result.
3. Inspect regressions per language even if overall accuracy improves. Verify execution authorization separately before enabling any external operation.

## Build a case

Start with the [sample](examples/case.json). Use opaque identifiers and remove private content.

Each `route_cases` row has a unique `id`, `language`, `allowed`, `required`, and `before` and `after` observations. An observation has the unique `tools` names actually offered and a boolean `unavailable`. Supply `expect_unavailable` when the requested capability must fail closed. In that case supply no allowed tools. Optional `prompt` is a label for human review only.

## Interpret the result

`unexpected` is set difference against the allowed menu. `missing` checks that the agent still has the required capability. If a translated request loses its calculator, compare the routing decision before checking tool definitions. Capture the next request too if the agent can discover additional tools. This tool does not infer intent from text or check later dispatch.

Install this whole directory under the host's skills directory. Keep the [workflow](SKILL.md), scripts and examples together.
