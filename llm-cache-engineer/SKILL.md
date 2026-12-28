---
name: llm-cache-engineer
description: "Investigate low cache reuse on OpenRouter, including free routes, using completed response usage and sanitized routing metadata."
---

# LLM Cache Engineer

1. Instrument the response adapter once per completed request. With streams, merge final usage into the request record and avoid counting intermediate chunks. Keep only model, provider and usage. Give each test session and stable prompt revision an opaque local label.
2. Reproduce a short conversation with one selected model. Keep tool definitions, system instructions and ordering identical. Move changing clock or progress data to the latest user turn only when this preserves semantics. Record the resolved route on every response.
3. Run the analyzer. Check coverage before interpreting the fraction. Split observations by resolved model and provider. A switch in a free router can coincide with a change in reuse. The trace cannot establish why a provider missed.
4. Repeat with the original and candidate prompt builder, preserving tool behavior. Compare matched routes, latency and answer quality. If the provider omits cache details, state that reuse is unmeasured. Avoid switching to a paid route or making live calls without permission.

## Reproduce and verify

Use Python 3.10+ with the standard library. Run `python3 scripts/tool.py examples/case.json` from this folder. Read the [example](examples/case.json) and [boundary tests](tests/test_tool.py) before adapting the [tool](scripts/tool.py) to project data.

Accepts one OpenAI-compatible response or a responses array in chronological order. Each row needs usage.prompt_tokens. Use usage.prompt_tokens_details.cached_tokens for reads. Optional session and prefix_id labels let the tool flag changes within interleaved conversations. Never put prompt text in these labels.

The example measures 1,600 reused tokens across 4,400 measured input tokens. A further 1,500 tokens lack cache data. The denominator excludes that request. An explicit zero is measured. Null reuse_fraction means no measured prompt volume. The last response switches model, provider and prefix together, so rerun with only one variable changed. Cache writes, billing discounts, tokenization and provider eligibility require separate evidence.

Return a minimal reproduction, the change or decision, the exact verification command and remaining uncertainty. Keep private input files outside the installed skill.

## Bound missing cache telemetry

Read `reuse_bounds` per route. The endpoints assign zero or full reuse to all unmeasured tokens. If two builds have overlapping bounds, recover final usage chunks before attributing an improvement. Compare `token_coverage` alongside request counts because one missing long context can dominate the estimate. These are deterministic bounds on captured traffic, independent of billing.

Run the [decision tests](tests/test_decision.py) with `python3 -B -m unittest discover -s tests -p test_decision.py -v` from this skill directory.

## Local exercise

Estimate total prompt reuse in the bundled OpenRouter example while preserving missing telemetry.

**Expected evidence** · Show coverage of 4400/5900 and bounds of 1600/5900 to 3100/5900. Identify the simultaneous route and prefix changes.
