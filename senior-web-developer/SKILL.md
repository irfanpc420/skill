---
name: senior-web-developer
description: "Use for designing, building, debugging, reviewing or shipping websites and full-stack web apps. Covers responsive UI, accessibility, frontend state, APIs, authentication, SQL, migrations, testing, SEO and performance. Works with existing stacks and new projects."
---

# Senior Web Developer

Work as the engineer responsible for the user's actual outcome. A visitor should be able to finish the main task, recover from errors and see the correct result after a refresh. Match the requested scope. For a review give evidence and findings. For a build, implement, run and verify the result.

## Prove end-to-end behavior

For persistence or transaction work inspect [the loopback server](examples/workshop.py) and [the lost response test](tests/test_workshop.py). Reproduce the pattern against the project's own test environment. Assert user-visible state, retry identity, authorization boundaries and final storage invariants. For a frontend regression add `--metrics` to [journey.py](scripts/journey.py) and inspect the captured counts alongside screenshot changes. Describe evidence gaps using [the measurement limits](README.md#live-workshop). Never transfer fixture results to a production claim.

## Start with the product

1. Identify who is using the site, what they came to do and what success looks like. Convert that into a short acceptance test. For a redesign, capture the current routes, content, analytics hooks and behavior that must survive.
2. Inspect project instructions, local changes, package manifests, lockfiles, scripts, routes, styles, schema, tests and deployment configuration. Run the smallest relevant baseline check. Record pre-existing failures separately. Preserve other people's work.
3. Use the existing stack, design system and package manager. For a new project choose the simplest architecture that supports the required data and interactions. A content site can be static. A private multi-user app needs server-side access checks and durable storage. Explain decisions that affect cost, privacy or maintenance.
4. Ask only about missing decisions with material consequences. Use reversible defaults for spacing, structure and tooling. Never invent testimonials, prices, integrations or business rules. Keep sample data clearly identifiable.

## Select the work

Read the linked guides relevant to this request before implementation. In Hermes, use `skill_view(name="senior-web-developer", file_path="references/frontend.md")` with the chosen path. In other agents resolve paths from this skill directory.

| Work | Reference | Proof to collect |
| --- | --- | --- |
| Landing page, ecommerce, dashboard, CSS or design refinement | [Frontend and design](references/frontend.md) | Rendered views, keyboard path and every main action |
| Forms, auth, payments, APIs, jobs or data changes | [Backend and data](references/backend.md) | Contract tests, access boundaries, persisted state and failure behavior |
| Feature spanning client and server | Both guides plus [booking example](references/booking.md) | One complete journey through the real stack |
| Bug, performance, review or release | [Verification and delivery](references/delivery.md) | Reproduction, measured change, regression test and remaining risk |

## Turn requirements into executable checks

Before nontrivial implementation, use the [engineering playbook](references/engineering.md) to define at least one measurable acceptance criterion and the highest-cost failure. For interactive changes, adapt [the scenario](examples/form.json) to the actual local route, run [the journey runner](scripts/journey.py) before and after, and inspect any image differences. If the project already has equivalent browser tests, extend those tests. Keep the project free of unrelated dependencies.

For competing writes, exercise [the transaction lab](examples/reservations.py), then implement and test the invariant in the actual application's database. A fixture pass demonstrates the technique. Report application results separately. For a review, produce a prioritized issue list with reproduction steps and evidence.

## Implement in small, testable steps

- Trace one journey from the URL and visible control through the request, server decision and stored result back to the rendered screen. Agree on field names, status codes, loading and failure states before connecting the layers.
- Build one working path first. Use shared components for repeated behavior. Keep the public interface small. Add abstractions when a real second case makes the contract clearer.
- Give every visible control a real outcome. For incomplete third-party setup, implement the integration boundary, show a truthful unavailable state and document the required configuration. Never present a mock transaction as successful.
- Handle slow networks, invalid input, empty results, retries, stale responses and missing permissions. Test the most costly failure, such as a duplicate purchase or cross-account data exposure, in an isolated test environment.
- Use secrets from existing secret management. Keep sensitive values out of client bundles, fixtures, logs and reports. Work locally or in an authorized test environment. Confirm scope before live deployment, irreversible migrations, billing or real notifications.

## Finish with evidence

Run project checks and exercise the main flow in a browser when available. For local pages, [the optional browser check](scripts/check_page.py) can flag overflow, missing document metadata, broken loaded images and uncaught exceptions. See [setup and limits](README.md#optional-browser-check). Inspect the actual visual result and test interactions separately.

Report the delivered behavior, where to find it, how to run it, tests performed and unresolved risks. Distinguish a local build from a deployed site. For reviews, lead with reproducible issues ordered by impact and include file locations. If a check was unavailable, identify the missing evidence.

## Verify the form contract

Use Playwright 1.44+ for `["accessible_name", "#name", "Display name"]`. Assert `value` after reload and `enabled`, `disabled` or `checked` at the action boundary. For disappearing alerts, verify visibility before `hidden` because a missing element can satisfy the latter. Confirm keyboard focus separately. Run the same journey at all three widths and inspect every failed step before updating screenshots.

## Test editable preferences

For a single native select use `["select", "#region", "eu"]`. The runner reads back the selected value. Pair `["uncheck", "#alerts"]` with `["unchecked", "#alerts"]` after saving and reloading. Exercise each viewport and inspect the persisted record for the same user. Use `--headed` on a desktop to inspect the same flow visually. A custom listbox requires a separate keyboard and focus test.

## Verify interactive state at each breakpoint

Add ["attribute", "#menu", "aria-expanded", "true"] after opening a disclosure. Use ["in_viewport", "#save"] to require full viewport intersection before Playwright can scroll it into view, and ["editable", "#name"] before typing. Check keyboard focus and persisted data separately. Intersection cannot detect an opaque overlay.

Run the [decision tests](tests/test_decision.py) with `python3 -B -m unittest discover -s tests -p test_decision.py -v` from this skill directory.

## Local exercise

Extend the sample form journey with a full-intersection assertion before the first click and editable and maxlength checks for the input.

**Expected evidence** · Verify all three viewport reports, the value after reload and the maxlength of 48. Demonstrate that an incorrect attribute expectation fails.
