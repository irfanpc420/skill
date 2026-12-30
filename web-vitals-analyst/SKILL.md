---
name: web-vitals-analyst
description: "Analyze real user monitoring exports for Core Web Vitals, separate missing interactions from measured zeros and identify poorly sampled page segments."
---

# Web Vitals Analyst

Use one final observation per navigation. Segment by page template and device class before computing nearest-rank p75. Retain missing INP when no interaction was observed. Never average page percentiles.

Compare p75 to field thresholds and disclose coverage. Prioritize one affected template, capture a reproduction trace and rerun the same segment after rollout. Lab measurements cannot replace field distributions.

From the installed folder run `python3 scripts/tool.py examples/case.json` to learn the format. Substitute a sanitized local case and compare the relevant output fields. [Input contract and limits](README.md).
