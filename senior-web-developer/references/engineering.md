# Engineering playbook

## Convert a feature into a contract

Use one row per distinct user outcome. Write a failing assertion before changing existing behavior. Fill in this example using the actual route, database and design system.

| Condition | Browser assertion | Server invariant | Regression check |
| --- | --- | --- | --- |
| Draft invalid | Error linked to field and focus returns | No write | Keyboard submit with empty input |
| Valid submission | Saved result survives refresh | One durable record per business key | Repeat with a new tab |
| Response lost after commit | UI reconciles by request ID | Replay returns the original ID | Drop the response once in a test adapter |
| Two tabs edit stale data | Conflict offers refresh and preserves the draft | Conditional update on the expected revision | Both tabs submit revision 3, only one creates revision 4 |
| New tenant selected | Previous tenant's rows disappear | Cache and authorization share tenant scope | Switch while the first request is delayed |

## Choose a rendering boundary

For a public indexable route, render meaningful HTML at build time when content is stable, or on the server when freshness matters. Hydrate only the interactive sections. For personalized requests, check the session before querying and isolate caches. A skeleton must preserve the final layout. Keep dates, default timezone and random IDs deterministic across server and hydration.

- React or Next.js — keep initial data near the route and parallelize independent reads. Limit client boundaries to interactive components. Test direct navigation and client transitions. Check the installed framework version before assuming a cache default.
- Vue or Nuxt — keep server state request-scoped, key asynchronous data by route and tenant, and clean up watchers on navigation. Compare server HTML with hydrated content.
- Django, Rails or Laravel — reuse policy objects, form validation and the ORM. Count queries for one record and twenty. Load related records explicitly and keep transaction boundaries in a service used by both HTTP and jobs.
- Client-only applications — preserve intentional URL state and cancel obsolete requests. When a stale request resolves after a newer one, guard the state commit with a request version as well as cancellation.

## Execute the UI contract

Work from this skill directory with Python 3.10+, Playwright, Pillow and Chromium. Use the [fixture](../examples/form.html) to verify the runner first.

```sh
python3 -m pip install playwright pillow
python3 -m playwright install chromium
python3 scripts/journey.py --fixture --out before
python3 scripts/journey.py --fixture --baseline before --out after
```

Copy [the JSON scenario](../examples/form.json) into a private test directory. Replace its selectors and expected text with your application's stable test IDs or semantic selectors. Review every step before running it. Use only a trusted local test app and isolated, resettable data. Each viewport uses a fresh browser context, but server writes persist across runs. Pages can redirect, submit forms and call external providers. Disable live integrations and avoid credentials or personal data in scenarios and images.

```sh
python3 scripts/journey.py --url http://127.0.0.1:3000/profile --spec profile.json --out baseline
python3 scripts/journey.py --url http://127.0.0.1:3000/profile --spec profile.json --baseline baseline --out candidate --tolerance 0.001
```

The [runner](../scripts/journey.py) accepts `click`, `check`, `visible` and `focus` with one selector. `focus` asserts the current focus. `fill`, `press` and `text` take a selector and string. `text` expects the entire normalized text. `count` takes a selector and integer. `reload` takes no arguments. Place a visible outcome assertion after asynchronous work. Use `--chromium` for an existing compatible executable.

Inspect `report.json` for the first failed step per viewport, uncaught errors, HTTP 5xx and page overflow. Review the final viewport PNGs and white pixels in each difference mask. A pixel counts if any RGB channel changes by more than 16. The default fails above 0.1% of pixels. Exit 0 means all checks passed, 1 signals findings and 2 signals a setup error. Use the same OS, browser, fonts, fixed fixture time and data across comparisons. Inspect intentional differences before approving a fresh baseline. Tiny changes can hide important text errors, so retain explicit text assertions.

## Execute the transaction contract

Run `python3 -m unittest discover -s tests -p "test_reservations.py" -v`. The [SQLite lab](../examples/reservations.py) starts independent connections together, serializes competing writers with `BEGIN IMMEDIATE`, enforces uniqueness and rolls back a failed outbox insert. [Tests](../tests/test_reservations.py) check both capacity and notification count. Inputs represent already authorized synthetic IDs. This is a persistence example, without an HTTP or identity layer.

When porting to a production database, use the [booking walkthrough](booking.md). Re-run concurrency tests against the actual engine with separate connections and the production isolation level. Capture a deadlock or conflict as a distinct result. Retry only whole, idempotent transactions with bounded backoff. Log the attempt count without recording customer data.

## Decide whether to ship

Establish a baseline for the changed route before optimizing. Pick measurable criteria such as compressed JS bytes, layout shift, database queries per request and p95 latency. For latency compare the same build mode, representative dataset, concurrency and sample size, and separate cold and warm requests. Report raw before and after values. Do not claim statistical confidence from a handful of loads.

For risky changes, use a reversible release flag, compatible schema and a small rollout. Name the metric, decision owner and rollback action. If a write format changed, test the prior version reading new data before promising rollback. Attach results, known gaps and the exact commands needed to reproduce them.
