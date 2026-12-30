# LLM Cache Engineer

Investigate low cache reuse on OpenRouter, including free routes, using completed response usage and sanitized routing metadata.

> $llm-cache-engineer Find out whether cache telemetry is missing or measured reuse fell. Keep unknown counts separate and propose one controlled rerun.

## Try it locally

Use Python 3.10+ with the standard library. On Windows replace `python3` with `py -3`. Run from this directory.

```sh
python3 scripts/tool.py examples/case.json
python3 -B -m unittest discover -s tests -v
```

Accepts one OpenAI-compatible response or a responses array in chronological order. Each row needs usage.prompt_tokens. Use usage.prompt_tokens_details.cached_tokens for reads. Optional session and prefix_id labels let the tool flag changes within interleaved conversations. Never put prompt text in these labels.

The example measures 1,600 reused tokens across 4,400 measured input tokens. A further 1,500 tokens lack cache data. The denominator excludes that request. An explicit zero is measured. Null reuse_fraction means no measured prompt volume. The last response switches model, provider and prefix together, so rerun with only one variable changed. Cache writes, billing discounts, tokenization and provider eligibility require separate evidence.

A successful exit indicates a completed analysis. Inspect the JSON findings before making a decision.

## Install

Copy this complete folder to `~/.agents/skills/llm-cache-engineer` or the active Hermes profile's skills directory and start a fresh session.

[Agent workflow](SKILL.md) · [Input](examples/case.json) · [Source](scripts/tool.py) · [Tests](tests/test_tool.py) · [License](LICENSE)

## Orion turn logs

Run `python3 scripts/tool.py examples/turns.log --orion-log` on a sanitized excerpt. The parser reads timestamped turn usage lines, ignores chat IDs and unrelated lines, and accepts both cache_covered and the older cache_prompt. Only explicit cache_reported=1 contributes measured reads. A reported split without a denominator uses the whole prompt. Unknown coverage stays out of the rate even when the aggregate cached count is zero. Turn totals can span several provider requests. Route labels describe the logged turn only.

For aggregate JSON add `usage.covered_prompt_tokens`. Compare `reuse_fraction` against `token_coverage` and `reuse_bounds`. Do not publish raw daemon logs. Missing lines cannot be inferred from this excerpt.
