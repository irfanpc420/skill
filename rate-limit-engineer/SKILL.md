---
name: rate-limit-engineer
description: "Simulate multi-tenant API admission, burst capacity and retry delays under a global and a per-tenant quota."
---

# Rate Limit Engineer

Choose one monotonic millisecond clock. Model request cost and burst separately from average throughput. Refill both buckets and debit them atomically only if both have capacity.

Inspect blocked tenants and recompute the earliest possible retry in the absence of new arrivals. Verify rejection leaves the other bucket unchanged. Test same-timestamp requests in both orders before selecting a fairness policy.

From the installed folder run `python3 scripts/tool.py examples/case.json` to learn the format. Substitute a sanitized local case and compare the relevant output fields. [Input contract and limits](README.md).
