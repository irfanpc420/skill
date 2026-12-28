---
name: llm-cache-engineer
description: "Investigate low cache reuse on OpenRouter, including free routes, using completed response usage and sanitized routing metadata."
---

# LLM Cache Engineer

## Measure reuse on OpenRouter or a compatible route

Keep one final usage record per completed request. Merge stream usage once. Save only the resolved model and provider, opaque session and prefix revision labels, and token counts. No prompts or secrets. Run `python3 scripts/tool.py usage.json` from this folder with one response or a chronological `responses` array. See [the input format](examples/case.json).

- Read `usage.prompt_tokens_details.cached_tokens`. Missing or null is unknown. Explicit zero is a measured miss.
- Measured reuse = cached tokens / prompt tokens with known cache counts. Sum tokens before dividing. Never average request percentages. No measured prompt volume means null.
- Coverage = measured prompt tokens / all prompt tokens. For whole-traffic bounds divide cached tokens by total tokens, then add all unknown tokens to the numerator for the upper bound. These are usage estimates. Pricing requires separate evidence.

Compare matched model and provider routes first. On free routing a provider change can coincide with a prefix change. Hold tools, order and system text fixed, vary one factor and compare coverage, bounds, latency and quality. Overlapping bounds alone cannot prove improvement. Keep volatile context late only if semantics allow it. Use saved captures unless the user authorized live calls or spending.
