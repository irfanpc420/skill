---
name: keyboard-focus-engineer
description: "Analyze keyboard interaction traces for dialog focus escape, broken tab cycles, stale return targets and missing reverse navigation."
---

# Keyboard Focus Engineer

Record focus after each completed key action. Derive expected tab order from visible enabled controls at that moment. For a modal, confirm initial focus, forward and reverse wrapping, and focus return to the trigger.

Report the first divergence and any unobserved transition. Reproduce in a real browser, including focus rings and assistive technology. Rebuild the expected order if the dialog changes while open.

From the installed folder run `python3 scripts/tool.py examples/case.json` to learn the format. Substitute a sanitized local case and compare the relevant output fields. [Input contract and limits](README.md).
