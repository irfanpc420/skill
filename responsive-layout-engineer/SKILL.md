---
name: responsive-layout-engineer
description: "Audit exported DOM rectangles at multiple widths for viewport overflow, missing primary controls, insufficient hit area and unintended overlap."
---

# Responsive Layout Engineer

Capture rectangles after fonts and layout settle. Use CSS pixels at explicit widths and consistent zoom. Export only controls expected to be visible. Exclude decorative backgrounds and intentional overlays.

Reproduce the first failing width and inspect both neighbors of the breakpoint. Fix the layout constraint and verify keyboard focus, text wrapping and actual hit testing in a browser. Geometry alone cannot prove usability.

From the installed folder run `python3 scripts/tool.py examples/case.json` to learn the format. Substitute a sanitized local case and compare the relevant output fields. [Input contract and limits](README.md).
