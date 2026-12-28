---
name: offline-web-engineer
description: "Implement service worker caching for public static assets, verify offline reloads and control version changes. Use for offline web readers, guides and PWA reliability."
---

# Offline Web Engineer

1. Split the public reading experience from authenticated data, payments and writes. Identify the smallest useful route and list its immutable dependencies. Confirm the server returns identical public bytes with and without a session. Exclude user-specific markup, device secrets and pages containing session data.
2. Add the registration script to a working copy. Build the allowlisted snapshot into a new folder. Check transfer size and inspect each generated path before serving that folder. A successful build alone cannot establish whether an asset is public.
3. Register within the narrowest intended path. Serve through HTTPS or a local loopback address. Inspect origin scope, cache name and the active controller. Do not replace an existing service worker without a migration plan.
4. Load once online. Wait for control, go offline and reload the route. Verify actual reading content and styling. Check that private query variants, requests with authorization, range reads and writes are never routed to the snapshot.
5. Change one file and repeat with two tabs. Check the waiting worker, close the old clients and verify activation and cleanup. Break an asset deliberately on a disposable server and confirm the deployed version remains usable. Test storage eviction and recovery on the target devices.

## Run and verify

Start from this skill directory with Python 3.10+. Run `python3 scripts/tool.py examples/case.json` and compare the output with [the operating notes](README.md). Inspect [the implementation](scripts/tool.py) and [boundary tests](tests/test_tool.py) before adapting the approach to a project. Keep private inputs outside the installed package.

The project contains a public list of relative paths and max_bytes. Include index.html with the exact registration tag in the sample. The generator copies only eligible assets, adds registration and worker files and measures the whole output. Existing output paths are preserved.

The service worker checks fetched bytes against the build digest and rejects private or no-store responses on installation. It handles exact public URLs and maps the scope root to index.html. It does not cache arbitrary navigations, API responses or query variants. The version changes with either asset bytes or worker implementation. The browser controls activation. This is a static shell. A web manifest, app icons, install eligibility and queued writes require separate product work.

For browser tests install Playwright and Chromium, or set SKILL_CHROMIUM to a system executable. The integration test creates a disposable loopback server, waits for control, disables networking and verifies the document, stylesheet and query isolation.

Report the user-visible outcome, the exact checks performed, the key evidence and remaining limitations. Clearly distinguish results from the fixture and results from the user's system.

## Plan a service worker update

Pass the previous report's `hashes` as `previous_hashes`. Check `delta.removed` for missing offline routes and `changed_bytes` for asset churn. This excludes sw.js. The installer still fetches the entire manifest. Test an old tab through activation and a fresh offline navigation before retiring assets.

Run the [decision tests](tests/test_decision.py) with `python3 -B -m unittest discover -s tests -p test_decision.py -v` from this skill directory.

## Local exercise

Use the first public snapshot hashes as the baseline. Rebuild unchanged and then change only the stylesheet in a temporary copy.

**Expected evidence** · First delta is zero. Second delta identifies only the stylesheet and changes the worker version. Confirm a network-disabled reload.
