---
name: flaky-test-analyst
description: "Diagnose inconsistent CI tests from repeated attempts at a fixed commit and environment. Expose failures masked by retries."
---

# Flaky Test Analyst

Pin the commit, worker image, seed and test order. Separate independent runs from retries of the same run. Compare first-attempt failure rates with the final status CI reports.

A retry pass is evidence of instability, not a diagnosis. Preserve failure output, repeat in isolation, then replay competing jobs to distinguish order dependence from resource exhaustion.

From the installed folder run `python3 scripts/tool.py examples/case.json` to learn the format. Substitute a sanitized local case and compare the relevant output fields. [Input contract and limits](README.md).
