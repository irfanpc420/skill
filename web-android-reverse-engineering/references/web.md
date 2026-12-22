# Reconstruct web behavior from shipped artifacts

## Recover a source position

Collect the exact generated file, its matching v3 map, the release identifier and the frame's coordinate convention. Prefer maps archived by the build pipeline. Keep private maps local. A file named `app.js` may represent many builds. Match build manifest entries, asset hashes and deployment records before interpreting a frame.

1. Determine whether the reporting tool uses zero-based columns or one-based display columns. The bundled tool expects a **one-based line and zero-based generated column**. For a confirmed one-based column of 11, pass 10. Use UTF-16 code units for generated JavaScript text. A byte offset in UTF-8 can disagree after non-ASCII characters.
2. Run `python3 scripts/analyze.py map examples/profile.map 1 10`. The synthetic map points to `Save.ts`, source index 1, original line 1, column 4. The generated segment begins at column 8. The requested position has no exact segment, so report the preceding anchor instead of guessing column 6.
3. Try line 2, column 5 on the same map. The unmapped segment ends the previous association. A null result should stay unresolved. Indexed maps with sections need a compatible build tool. Never pair a stack with the nearest release by date alone.
4. Resolve the source index in the private build workspace. Basenames can collide. Check sourceRoot, bundler namespaces and chained transforms. With multiple compilation stages, feed the resolved line and column to the prior stage only when its generated file matches. Record each transform.

The [decoder](../scripts/web.py) reads base64 VLQ segments. Generated column resets on each semicolon. Source index, original line, original column and optional name index carry across lines. A single-field segment marks an unmapped region. The tool omits embedded source and symbol text. Consult [ECMA-426](https://tc39.es/ecma426/) for format details.

## Recover a feature path

Start from a named action on the team's local debug build. Use the source tree or a matched bundle and source map. Keep an evidence table with the following checkpoints.

| Checkpoint | Evidence to capture | Common misreading |
| --- | --- | --- |
| Event | Accessible control, event type and one timestamp | A double click can generate two independent actions |
| State | Previous value, reducer or store transition, render commit | A scheduled update may be superseded |
| Persistence | Storage layer, operation result and schema version | Optimistic UI can precede the durable write |
| Response | Sanitized status class, duration, completion order | The oldest request can finish last |
| Hydration | Value after fresh navigation and reload | A cached view can conceal a stale record |

Use source-level breakpoints in an owned build. Follow call sites, scheduled callbacks and state subscribers. Split one long minified expression into a local annotated copy for reading. Pretty printing changes offsets, so record original positions first. A retained import is weak evidence of execution. Confirm with a local trace. Document inferred names as role-based aliases.

For a stale search bug, drive a local fake adapter with two promises. Start A, start B, resolve B, resolve A. If the rendered list switches back to A, test a request-generation guard before committing state. Assert both the displayed query and the selected row after navigation. Repeat with a component unmount to distinguish stale responses from a leaked subscription.

## Compare HAR files

Use a sanitized capture exported by the owner. Do not upload raw HARs. They may contain cookies, query parameters, account details and request bodies even when the UI hides them. Match the starting route, cache state, throttling, device and capture window. Keep service-worker and ordinary network runs separate.

Run `python3 scripts/analyze.py har examples/before.har --compare examples/after.har`. Read known body count before comparing totals. Negative sizes and durations are unknown. The tool groups response types, status classes and nearest-rank request durations. It does not output URLs, headers, bodies or request parameters.

In the exercise, body bytes rise from 21,200 to 40,600 and a JSON response appears. The samples have two and three requests. Their p95 values are merely maxima here. The captures support a byte increase, not a page-speed conclusion. Compare repeated controlled loads, inspect rendering milestones and identify which responses block visible work. Parallel request durations cannot be summed into wall-clock load time.

Use [Chrome performance tooling](https://developer.chrome.com/docs/devtools/performance/) on a local reproduction to distinguish main-thread work, network wait, font reflow and hydration. For a CPU hypothesis, compare scripting time on equivalent hardware while holding the response fixed.
