# Verification and delivery

## Choose checks by risk

| Change | Minimum useful evidence |
| --- | --- |
| Layout or interaction | Rendered screenshots at relevant sizes, keyboard journey, long and empty content |
| Client state | Slow request, stale response, refresh and back navigation |
| API or permission | Success and denial with distinct test accounts, validation errors, stable response shape |
| Data migration | Apply to a disposable database with existing rows, verify results and compatibility with previous code |
| Critical transaction | Integration test for failure or retry plus one realistic browser journey |
| Production fix | Reproduction before the fix, regression check afterward and a targeted release signal |

Use project scripts for formatting, lint, type checks, tests and production build. Read what scripts do before running them. Avoid commands that publish, migrate live data or send messages during verification. Use a disposable database and test provider accounts.

## Debug a symptom

1. Reproduce the exact route, actor, action and viewport. Note expected and observed behavior. Separate existing issues from the current change.
2. Narrow the boundary using the browser console, network timing, response status, server logs, query count or a failing test. Redact credentials and private records.
3. Write a minimal failing case when possible. Change one cause, repeat the same case and verify a neighboring success path. A timeout increase alone needs evidence that the underlying work is healthy.
4. For a review, prioritize user impact and likelihood. Give the location, triggering input, consequence and a concrete fix. Distinguish a confirmed defect from an open question.

## Check the browser

Use the app's normal development or preview command. Exercise the full path with real controls and stable role or label selectors. Assert visible outcomes and persisted results instead of relying on arbitrary delays. Inspect mobile and desktop screens. Include a second browser engine when platform-specific behavior matters.

For a local smoke test use the [optional checker](../README.md#optional-browser-check). It opens a fresh unauthenticated Chromium page for each width. Inspect screenshots or the rendered site yourself for poor hierarchy, clipped text inside components, contrast, focus and touch usability. The checker cannot validate the entire user journey.

## Measure performance

Use a production build and comparable device and network conditions. Identify the slowest part before changing code. Inspect request waterfalls, image bytes, hydration work, long tasks and server timings. Change one bottleneck and repeat the measurement.

[Core Web Vitals](https://web.dev/articles/vitals) targets at the 75th percentile of real visits are LCP ≤ 2.5 s, INP ≤ 200 ms and CLS ≤ 0.1. Separate field data from local lab measurements. A single Lighthouse run cannot establish real-user performance.

## Release when requested

- Confirm the intended target, account, branch and environment. Check required variables by name and verify service access without printing secrets. Check URL configuration, callback domains and cache invalidation.
- Make the previous build and recovery procedure available. Sequence database and application deployments for compatibility. Define when an error spike or failed critical action warrants rollback.
- After an authorized deployment, verify the intended URL, a safe read path and health signals. Use test accounts for state-changing checks only when permitted. Watch server errors and client exceptions. If verification fails, distinguish application rollback from data recovery.
- Summarize changes, exact checks, results, configuration still needed and any limitations. Link the deployed URL only if verified.
