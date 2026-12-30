# Browser Interaction Engineer

Debug unstable Playwright actions in local forms, rerendered buttons, iframes and duplicate accessible names in headed or headless Chromium.

> $browser-interaction-engineer Reproduce the wrong click on a local fixture, fix locator scope, and prove the typed value and success state across rerenders.

## Try it locally

Use Python 3.10+ and Playwright 1.44+ with Chromium. Install with `python3 -m pip install "playwright>=1.44"` and `python3 -m playwright install chromium`, or set `SKILL_CHROMIUM` to an installed browser executable. On Windows replace `python3` with `py -3`. Run from this directory.

```sh
python3 scripts/tool.py examples/case.json
python3 -B -m unittest discover -s tests -v
python3 scripts/tool.py examples/case.json --headed
```

Actions support fill by textbox name and exact value, or click by button name and expected text in one status region. An optional frame selects a single iframe by title. The fixture replaces its button on input. Reduce maxlength to 4 to reproduce a readback failure, or duplicate the button to reproduce an ambiguous target.

Use trusted self-contained HTML only. The replay uses a fresh Chromium context and routes HTTP requests locally. This is a test harness and executes fixture JavaScript. No external site or live profile is required. Exit 1 identifies a failed action and phase, exit 2 a setup or input problem.

Pass `--html path/to/form.html` to change the page. The default is [form.html](examples/form.html) beside the case. A visible browser requires a desktop display.

## Install

Copy this complete folder to `~/.agents/skills/browser-interaction-engineer` or the active Hermes profile's skills directory and start a fresh session.

[Agent workflow](SKILL.md) · [Input](examples/case.json) · [Source](scripts/tool.py) · [Tests](tests/test_tool.py) · [License](LICENSE)

## Detect a false success after clicking

Set `verify_after_click` to true on forms that must keep their values. The check repeats guarded reads when the status appears, so a green banner cannot conceal a field reset in the same handler. Inspect `pre_click` and `post_click` separately. Keep this option off for forms designed to clear on submit. Verify a separate saved-state view in that case. A single read cannot detect an arbitrarily late rollback.
