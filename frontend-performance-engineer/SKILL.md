---
name: frontend-performance-engineer
description: "Reduce frontend asset transfer and investigate browser regressions using local HAR and sanitized journey metrics. Use for bundle budgets, page weight and cache comparisons."
---

# Frontend Performance Engineer

## Implement and verify

1. Pin the route, browser version, viewport, network profile and scenario. Reproduce the issue with one cold profile and one warm profile. Keep local captures private. HAR files can contain credentials, request bodies and search terms.

2. Separate response body bytes from decoded resource sizes and count unknown entries. Compare equivalent runs by media type. Capture a performance trace to distinguish transfer time, script execution, layout work and image decode.

3. Pick the dominant resource in the network panel and map it back to a source import or component. Test route-level splitting, accurate responsive image sizes or font subsetting as appropriate. Avoid deferring the LCP asset or hiding a late layout shift.

4. Implement one change, repeat at least three comparable journeys and check the median. Verify interactive readiness, keyboard operation, responsive images and fallback behavior. Confirm that moving code did not introduce a request waterfall.

5. Store only sanitized metrics with the build. Fail the budget when known bytes already exceed it. Treat incomplete measurements separately. Confirm field LCP, INP and CLS from appropriate user data before claiming a real-world improvement.

## Local analysis

From this skill folder, run `python3 scripts/tool.py examples/case.json` to see the [sample](examples/case.json). For project data use `python3 scripts/tool.py --files capture.har`. Inspect the [source](scripts/tool.py) and [tests](tests/test_tool.py) when adapting the check.

Use a HAR file or the minimal metrics emitted by the web journey tool. The sample sets explicit body-byte caps for total transfer and JavaScript. Use a JSON case with log and budgets for custom limits. A plain HAR has no assumed caps. A negative or absent bodySize is unknown. The tool avoids URLs and payloads in its output. Headers and protocol overhead are outside this measurement.

## Delivery

Respect project instructions and existing edits. For implementation requests, make the change in the project, include the regression test and rerun the relevant checks. For review requests, report evidence and locations. Record before and after results, remaining uncertainty and the rollback path. Keep private inputs and generated reports outside the installed skill.

## Locate the transfer to investigate

Use `largest_known` to open up to five one-based entry positions in the private HAR. Check the initiator and route before changing a bundle. Repeat a cold load with the same cache policy. An unknown image size can hide a larger transfer, so report missing counts alongside any measured saving. Keep URLs and headers out of shared reports.

## Detect request fan-out

Supply `max_requests` alongside byte budgets, for example {"total":30,"script":6}. HAR entries with unknown body size still count toward request caps. Compare equivalent cold navigations and check redirects and chunk splitting before consolidating assets. Evaluate warm navigations separately.

Run the [decision tests](tests/test_decision.py) with `python3 -B -m unittest discover -s tests -p test_decision.py -v` from this skill directory.

## Local exercise

Cap the example at three requests overall and zero images. Keep the unknown image body size.

**Expected evidence** · Report the total request count within budget and the image count over budget. Total bytes remain incomplete.
