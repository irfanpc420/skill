---
name: android-frame-engineer
description: "Analyze Android UI jank from saved dumpsys gfxinfo framestats. Use for missed display deadlines, frame bursts and comparisons across refresh rates."
---

# Android Frame Engineer

1. Record package, build, device, display mode, thermal state and a repeatable interaction. Capture a short baseline and candidate with comparable startup and warm-up. Use authorized read-only device access or existing exports.
2. Analyze the capture per PROFILEDATA block. Check flagged, malformed and unexecuted rows before comparing a rate. Prefer each reported absolute deadline. Record how many frames used a fallback and whether the refresh rate varied.
3. Locate the worst burst and align its monotonic timestamps to a Perfetto trace. Late Vsync delivery suggests scheduling investigation. Delayed DrawStart can indicate main-thread work. A large span after submission requires looking at RenderThread, GPU and compositor evidence. Offsets alone cannot establish the bottleneck.
4. Change only the implicated path. Repeat on the same device with the same gesture and view state. Compare miss counts with valid frame counts, p95, longest burst and the trace evidence. Keep separate windows separate.
5. Check visual correctness, input latency and memory after the change. If the surface uses a native game renderer or SurfaceView, obtain its own frame timeline rather than assuming gfxinfo captures everything.

## Run and verify

Start from this skill directory with Python 3.10+. Run `python3 scripts/tool.py examples/case.json` and compare the output with [the operating notes](README.md). Inspect [the implementation](scripts/tool.py) and [boundary tests](tests/test_tool.py) before adapting the approach to a project. Keep private inputs outside the installed package.

For a connected authorized test device, a typical capture command is adb shell dumpsys gfxinfo com.example.app framestats > frames.txt. Substitute the actual package. Keep the complete markers and save UTF-8. The tool runs offline and does not connect to the phone. Native input accepts trailing CSV commas and multiple blocks.

Duration is FrameCompleted minus IntendedVsync in nanoseconds. The fallback is 1,000 ms divided by the selected Hz. Contiguous late rows form bursts until a good, excluded or widely separated frame. Row numbers start at one within a block. Milestones are milliseconds from intended vsync. Overrun counts do not establish how many display refreshes were actually dropped.

The sample has four valid frames, one flagged row and three late frames. Row 5 takes 10 ms and exceeds its own deadline even though a fixed 60 Hz budget would admit it. A block with no valid frames has no percentile.

Report the user-visible outcome, the exact checks performed, the key evidence and remaining limitations. Clearly distinguish results from the fixture and results from the user's system.

## Separate recorded deadlines from estimates

Compare `by_basis.deadline.late_fraction` between equal journeys first. A null fraction means there is no sample. Recompute the fallback group at the device refresh rate. A changing mix of estimated frames can move the combined rate even when measured performance is stable. Overrun sums are frame costs and may overlap in wall time.

Run the [decision tests](tests/test_decision.py) with `python3 -B -m unittest discover -s tests -p test_decision.py -v` from this skill directory.

## Local exercise

Replay the same sample dump with and without the FrameDeadline column name at 60 Hz.

**Expected evidence** · Three of four measured frames miss deadline. Two of four estimates miss. Retain the flagged exclusion and explain the change of basis.
