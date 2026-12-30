---
name: http-retry-engineer
description: "Review HTTP retry behavior for ambiguous writes, transient errors, retry budgets and server-directed backoff without sending requests."
---

# HTTP Retry Engineer

Map the observed failure to a receiver outcome. An unknown write outcome requires reconciliation unless the receiver atomically deduplicates the same operation. A timeout alone cannot prove rejection.

Honor the server minimum wait, apply capped exponential backoff with jitter in production and reserve time for the next attempt. Bound retries at one layer. Report the first disallowed attempt and total elapsed time.

From the installed folder run `python3 scripts/tool.py examples/case.json` to learn the format. Substitute a sanitized local case and compare the relevant output fields. [Input contract and limits](README.md).
