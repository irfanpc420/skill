# Context Budget Engineer

Fit multi-turn agent context into a measured token limit without splitting tool exchanges or losing required evidence. Plan compaction with explicit dependencies.

> $context-budget-engineer Fit a request into the context limit and explain which evidence was retained.

## Run offline

Use Python 3.10+ from this skill folder. On Windows replace `python3` with `py -3`. The tool reads one local JSON file and prints JSON. It uses only the standard library. Exit 2 means invalid input. A successful analysis can report problems.

```sh
python3 scripts/tool.py examples/case.json
python3 -B -m unittest discover -s tests -v
```

## Decision procedure

Use provider-specific counts including wrappers. Reserve output capacity and tool overhead first. Put an assistant call and all matching replies in one atomic block. Pin policy, latest user intent and active operations.

Keep every dependency of a retained block. If pinned blocks alone exceed the limit, stop and shorten the source or change the model. Remove optional history as whole units and rerun a final serialized token count. Compare stable prefix length with the last request. Never promise a cache hit based on a shared prefix.

## Build a case

Start with the [sample](examples/case.json). Use opaque identifiers and remove private content.

Use `context_blocks` in original order. Each has an `id`, a positive integer `tokens`, optional boolean `pinned`, integer `priority` (higher first) and `needs` listing earlier IDs. Set `limit_tokens`, `reserve_tokens` and `overhead_tokens`. Include tool definitions and message separators exactly once. Supply `previous_ids` only for exact unchanged block versions.

## Algorithm and limits

The mandatory dependency closure goes first. Greedy admission then considers higher priority and more recent blocks, preserving original order on output. It can skip an expensive candidate. It does not maximize total value. The shared prefix metric counts whole retained input blocks only, excluding overhead. Token counts from different tokenizers cannot be combined reliably. Test a case one token below the mandatory threshold and ensure the host does not submit the request.

Install this whole directory under the host's skills directory. Keep the [workflow](SKILL.md), scripts and examples together.
