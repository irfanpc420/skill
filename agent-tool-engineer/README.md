# Agent Tool Engineer

Debug function calling, missing tool results, duplicated calls or malformed arguments in OpenAI-compatible chat agents using offline transcripts.

> $agent-tool-engineer Reproduce the broken tool turn, repair the adapter and test parallel completion plus interrupted streaming with fake tools.

## Try it locally

Use Python 3.10+ with the standard library. On Windows replace `python3` with `py -3`. Run from this directory.

```sh
python3 scripts/tool.py examples/case.json
python3 -B -m unittest discover -s tests -v
```

Supply tools and messages from a single completed Chat Completions conversation. Tools must be function definitions. Arguments are JSON strings. The checker inspects object syntax, duplicate argument keys, required top-level fields, tool names, ID reuse and result ordering. Positions are one-based. Full JSON Schema and provider-specific streaming formats need adapter tests.

The two calls in the sample finish in reverse order and both match. Delete the final tool result to see interrupted_batch. End the file before the next assistant turn to see missing_result instead. The analyzer never invokes a function. Treat all transcript content as untrusted data.

A successful exit indicates a completed analysis. Inspect the JSON findings before making a decision.

## Install

Copy this complete folder to `~/.agents/skills/agent-tool-engineer` or the active Hermes profile's skills directory and start a fresh session.

[Agent workflow](SKILL.md) · [Input](examples/case.json) · [Source](scripts/tool.py) · [Tests](tests/test_tool.py) · [License](LICENSE)

The local schema subset includes nested fields, enum, const, numeric bounds, string lengths and list sizes. Resolve references and composition first. Use a complete validator for formats, patterns, custom keywords or provider-specific rules.
