---
name: connection-pool-engineer
description: "Estimate checkout wait, timeouts and connection limits across replicas from measured request arrivals and hold times."
---

# Connection Pool Engineer

Measure time from checkout to release separately from time queued. Multiply per-process capacity by the maximum simultaneous replicas during deployment. Reserve operator and background connections first.

Replay a fixed trace with FIFO checkout. Compare queue delay and discarded work at two sizes. A larger pool can shift contention to the database. Verify query latency and transaction duration before raising a live limit.

From the installed folder run `python3 scripts/tool.py examples/case.json` to learn the format. Substitute a sanitized local case and compare the relevant output fields. [Input contract and limits](README.md).
