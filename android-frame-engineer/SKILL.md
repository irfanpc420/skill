---
name: android-frame-engineer
description: "Analyze Android UI jank from saved dumpsys gfxinfo framestats. Use for missed display deadlines, frame bursts and comparisons across refresh rates."
---

# Android Frame Engineer

## Locate missed Android frame deadlines

Capture the same build variant, gesture, display mode, warm-up and thermal state. For an authorized device save `adb shell dumpsys gfxinfo PACKAGE framestats` as UTF-8. Keep both PROFILEDATA markers for every window. From this folder run `python3 scripts/tool.py frames.txt --raw --hz 90` with the actual fallback refresh rate. For JSON omit `--raw` and follow [this format](examples/case.json).

1. Check Flags, IntendedVsync and FrameCompleted. Exclude flagged or invalid rows. Each window has its own denominator. No valid sample means no percentile.
2. Prefer a valid FrameDeadline over the refresh estimate. A frame is late when FrameCompleted exceeds that deadline. Only when the deadline is unusable, compare duration in milliseconds to 1000 / Hz. Equality is on time.
3. Compare `by_basis.deadline.late_fraction` across matched traces first. Report fallback coverage separately. A changing share of estimates can move the combined rate. A good frame, exclusion or large gap ends a late burst.
4. Align the worst burst with Perfetto using monotonic timestamps. Inspect scheduling for late Vsync, main-thread work for delayed DrawStart and RenderThread or GPU traces after submission. Offsets alone cannot assign blame. Native surfaces can require their own frame timeline.

Repeat after the change. Report valid and late counts, p95 duration, longest burst, trace evidence and any visual or latency regression. Summed overruns may overlap in time.
