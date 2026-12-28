---
name: browser-interaction-engineer
description: "Debug unstable Playwright actions in local forms, rerendered buttons, iframes and duplicate accessible names in headed or headless Chromium."
---

# Browser Interaction Engineer

1. Reduce the bug to a trusted HTML fixture with synthetic values. Recreate the relevant label, role, frame, form validation and asynchronous replacement. Keep account credentials and production sessions out of the replay.
2. Resolve a single exact accessible name in the intended frame. When resolution fails, inspect the accessible tree for duplicates or a missing label. Scope to a specific dialog or row in the application test. Avoid positional or forced clicks.
3. Fill and check the actual value after the input handler. If a mask intentionally transforms text, define its expected normalized value in the project test. For key-driven widgets exercise keyboard events and verify the committed value.
4. Click once and wait for a distinct visible result. A missing confirmation leaves the outcome uncertain. Inspect persisted state before any further submission. Run again headlessly and with a visible browser using fresh state. Save a minimal failing fixture and the failing phase.

## Reproduce and verify

Use Python 3.10+ and Playwright 1.44+ with Chromium. Install with `python3 -m pip install "playwright>=1.44"` and `python3 -m playwright install chromium`, or set `SKILL_CHROMIUM` to an installed browser executable. Run `python3 scripts/tool.py examples/case.json` from this folder. Read the [example](examples/case.json) and [boundary tests](tests/test_tool.py) before adapting the [tool](scripts/tool.py) to project data.

Actions support fill by textbox name and exact value, or click by button name and expected text in one status region. An optional frame selects a single iframe by title. The fixture replaces its button on input. Reduce maxlength to 4 to reproduce a readback failure, or duplicate the button to reproduce an ambiguous target.

Use trusted self-contained HTML only. The replay uses a fresh Chromium context and routes HTTP requests locally. This is a test harness and executes fixture JavaScript. No external site or live profile is required. Exit 1 identifies a failed action and phase, exit 2 a setup or input problem.

Return a minimal reproduction, the change or decision, the exact verification command and remaining uncertainty. Keep private input files outside the installed skill.

## Catch form drift before a click

Enable `"guard_fills": true` in the JSON case. Every fill since the last confirmed click is read back again by frame and exact textbox name. A missing field, hidden field or changed value can stop the action at `pre_click`. Reproduce the rerender and inspect controlled state. A final read cannot guarantee atomic submission, so still verify the saved payload.

Run the [decision tests](tests/test_decision.py) with `python3 -B -m unittest discover -s tests -p test_decision.py -v` from this skill directory.

## Local exercise

Use the local draft editor. Fill a second field that silently resets Title just before Save. Enable guard_fills.

**Expected evidence** · Stop at pre_click without submitting or logging field contents. Fix the reset and demonstrate one confirmed save.
