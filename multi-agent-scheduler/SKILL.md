---
name: multi-agent-scheduler
description: "Plan parallel engineering tasks with dependencies, worker limits and conflicting file or resource reservations. Detect cycles and estimate makespan offline."
---

# Multi-Agent Scheduler

First check the dependency graph. A cycle blocks scheduling. Exclusive resources can only serve one worker at a time. Start other independent work in parallel. Compare estimated time to the serial plan.

Run `python3 scripts/tool.py CASE.json` on a local export. See [fields and checks](README.md).
