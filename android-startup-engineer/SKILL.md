---
name: android-startup-engineer
description: "Investigate Android cold, warm or hot startup regressions from AndroidX Macrobenchmark JSON and correlate results with Perfetto traces."
---

# Android Startup Engineer

1. Select the same release-like build variant, benchmark class, launch mode, compilation mode and device. Record battery, thermal state and OS build. Interleave runs where possible. Keep cold, warm and hot starts separate.
2. Inspect timeToInitialDisplayMs for the first rendered frame. Use timeToFullDisplayMs only when the app signals reportFullyDrawn at a meaningful ready state. Name the chosen metric and budget before comparing.
3. Open a median run and a tail run in Perfetto. Align process start, application initialization, activity creation, frame rendering and ready state. Check for synchronous database opens or binder waits before moving work.
4. Defer only optional work. Preserve deep links and state restoration. Repeat the benchmark and a user interaction after launch. A faster first frame with a slower usable screen needs further investigation.

## Reproduce and verify

Use Python 3.10+ with the standard library. Run `python3 scripts/tool.py examples/case.json` from this folder. Read the [example](examples/case.json) and [boundary tests](tests/test_tool.py) before adapting the [tool](scripts/tool.py) to project data.

Choose one exact name, className and params in selection. The embedded reports use AndroidX benchmark structure. For exported files keep selection and max_increase_ms in case.json and pass --reports before.json after.json. The metric defaults to timeToInitialDisplayMs. The tool compares raw runs, reports the median, median absolute deviation and nearest-rank p90, and holds if the device or fingerprint is missing or differs, or either side has fewer than five runs.

The example rises from 436 ms to 485 ms against a 25 ms allowance. The decision uses the median only. The p90 needs manual review. Matching build metadata cannot prove equivalent thermal or compilation state.

Return a minimal reproduction, the change or decision, the exact verification command and remaining uncertainty. Keep private input files outside the installed skill.
