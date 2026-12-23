# Senior Web Developer

A full-stack engineering skill for Hermes Agent and compatible assistants. Use it to take a feature from a product brief through interface design, implementation, testing and release planning. It adapts to the project's existing language, framework and database.

[Agent instructions](SKILL.md) · [Frontend](references/frontend.md) · [Backend](references/backend.md) · [Verification](references/delivery.md) · [Worked example](references/booking.md)

## Live workshop

Run `python3 examples/workshop.py` from this directory. It opens an ephemeral loopback server and prints two private links for synthetic attendees. Open both before claiming the last seat. Refresh and check isolation. Press Enter in the terminal to discard the database. The ticket URLs are local test shortcuts. Do not use this example as an authentication system or expose the server.

The [end-to-end test](tests/test_workshop.py) lets the first POST commit to SQLite, drops its response in Chromium and verifies a retry reuses the same key. It checks that the second attendee sees a full session and exactly one booking and one notification job remain. Run `python3 -m unittest discover -s tests -p "test_workshop.py"` with the dependencies below.

Add `--metrics` to a [browser journey](scripts/journey.py) to emit one minimal HAR-shaped JSON fragment per viewport. It contains coarse response types, status, body sizes and timings for completed requests, omitting URLs, headers and bodies. Unfinished requests and background activity may be absent. These fragments are inputs to the hub's release analyzer. They are not full HAR exports. Keep screenshots private.

## Install

Extract the [Skill Hub ZIP](https://github.com/irfanpc420/skill/archive/refs/heads/main.zip) and copy the entire `senior-web-developer` folder to your agent's skills directory. For the default Hermes profile, check that `~/.hermes/skills/senior-web-developer/SKILL.md` exists. Start a fresh session and ask the agent to load `senior-web-developer`. The guides need no additional packages.

## Try a task

| Goal | Example request |
| --- | --- |
| Build a site | “Create a responsive portfolio for a furniture studio using our existing images. Make the project gallery keyboard accessible and verify the inquiry form.” |
| Ship a feature | “Add workshop reservations to this app. Two people may try to book the last seat. Implement the API, UI and database tests.” |
| Improve an interface | “Review our checkout on a small phone, fix the biggest obstacle to completing payment and show how you tested it.” |
| Diagnose a backend issue | “Reproduce the slow order list with representative local data. Measure the queries before and after your change.” |

The [booking walkthrough](references/booking.md) shows how a single requirement affects the interface, transaction, retry policy and tests. The assistant should adapt these decisions to the actual product.

## Advanced engineering tools

The [engineering playbook](references/engineering.md) includes rendering decisions, testable UI contracts, concurrency and rollout criteria. Run the [browser journey](scripts/journey.py) to verify actual interactions across three viewports and compare screenshots. Try the [SQLite booking lab](examples/reservations.py) to reproduce races, idempotent retries and rollback with no external database.

```sh
python3 -m unittest discover -s tests -p "test_reservations.py" -v
python3 -m pip install playwright pillow
python3 -m playwright install chromium
python3 scripts/journey.py --fixture --out first
python3 scripts/journey.py --fixture --baseline first --out second
```

Adapt [the fixture scenario](examples/form.json) for your own local app. Use only disposable data. Screenshots and JSON reports stay in the specified output folder.

## Optional browser check

Use this for a trusted local development site. The page runs its own JavaScript and may contact external services or redirect. Use test data and sandbox provider accounts. The checker opens a fresh Chromium page at 360, 768 and 1440 CSS pixels and reports HTTP status, horizontal overflow, missing title, language or viewport metadata, broken loaded images and uncaught page errors.

From this skill directory, use Python 3.10+ in a virtual environment. On Windows use `py -3` in place of `python3` outside an activated environment. The installation downloads Playwright and Chromium.

```sh
python3 -m pip install playwright
python3 -m playwright install chromium
```

Start your application in a separate terminal. Replace the port and selector below with your app's actual HTTP loopback URL and a visible element that appears when the page is ready.

```sh
python3 scripts/check_page.py http://127.0.0.1:3000/ --ready "main" --screenshots review-01
```

- Omit `--screenshots` for JSON only. Otherwise choose a new directory each run. Keep screenshots containing private data out of source control.
- Omit `--ready` to check after page load and font readiness. For client-rendered pages choose a selector that signals content has arrived.
- A compatible system browser can be selected with `--chromium /path/to/chromium`.
- Exit code `0` means the listed checks passed, `1` indicates page findings and `2` indicates a setup or execution failure.

These are viewport checks in Chromium. They do not establish accessibility compliance, visual quality, real-device behavior, authentication, API correctness or production performance. Run the project's own test suite and manually verify the main journey.

## Test the checker

Run `python3 -m unittest discover -s tests -v` in this folder with Playwright, Chromium and Pillow installed. Set `SKILL_CHROMIUM` to use a compatible system Chromium. The suite uses loopback HTTP, in-memory browser responses, generated images and temporary SQLite databases.

## Verify the form contract

Use Playwright 1.44+ for `["accessible_name", "#name", "Display name"]`. Assert `value` after reload and `enabled`, `disabled` or `checked` at the action boundary. For disappearing alerts, verify visibility before `hidden` because a missing element can satisfy the latter. Confirm keyboard focus separately. Run the same journey at all three widths and inspect every failed step before updating screenshots.

[MIT License](LICENSE)
