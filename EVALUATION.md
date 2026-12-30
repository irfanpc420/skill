# Skill Hub acceptance checks

## Measured model behavior

[Read the small-model results and limitations](evaluation/README.md). A paired decision probe and an argument generation test measure different abilities. Keep the checkout, answer key and recorded results outside the evaluation workspace. Give each arm equivalent tool access, and change only the supplied instructions. For a deployment comparison record the actual artifact, model and route, input and output tokens, retries, duration, execution errors and a separately verified success criterion. Use a fresh task after revising instructions.

## Reproduce tool checks

Use a POSIX development host with Python 3.10+, sh, awk and Godot 4 (tested with 4.7.2). Run from the repository root. Use a Python virtual environment. Install browser support once.

```sh
python3 -m pip install "playwright>=1.44" pillow numpy
python3 -m pip install -r requirements-office.txt
python3 -m playwright install chromium
python3 -B verify.py --report results.json
```

For the [video suite](video-production-studio/README.md) install FFmpeg with libx264, AAC and libass plus ffprobe and an available bold font. The suite renders temporary clips, exercises the audio mix, imports timed captions and verifies decoded frames. LTX-Video inference requires a separate compatible GPU and model. The suite checks request preparation only.

Use a fresh report path. If using system executables, set `SKILL_CHROMIUM` and `GODOT_BIN` to their paths. The runner starts disposable local test services and invokes each discovered suite independently, exercises each demo and checks that repeated installations preserve the existing copy. It copies the game to temporary storage, checks its success marker, verifies a generated module ZIP and reads three browser metric fragments through the release analyzer. No connected phone, root access, cloud token or live website is required. A failed dependency or skipped suite prevents an all-green result.

## Version 11 checks

The runner validates each standalone command template against its packaged example. It executes the bound argument array directly in the skill directory, exercises a filename containing spaces and a shell metacharacter, rejects incomplete bindings, and compares 28 additional auto-routed exports to explicit runs. The earlier five routes retain their independent fixture checks.

Run the new agent pack on a fresh installation and compare individual decisions. A tool that reports a hold can still exit successfully.

```sh
python3 hub.py drill --pack agent-ops --check
python3 hub.py run llm-cache-engineer llm-cache-engineer/examples/turns.log --orion-log
python3 hub.py test multi-agent-scheduler
python3 hub.py test rate-limit-engineer
```

The scheduler rechecks 80 seeded dependency graphs for precedence, capacity and exclusive resource constraints. The rate limiter compares 500 seeded requests to a separate exact-fraction calculation. The [paired small-model results](evaluation/README.md) remain separate from these checks.

## Reproduce integration scenarios

The suite launches every skill through its hub entry point and compares seven native file readers with their JSON cases using paths containing spaces. It checks a multi-skill install and a second batch containing an already installed target. Three browser runs exercise a form's accessible name and persisted value. Separate tools check the form references and the browser request counts.

For hands-on testing, make copies of the input files outside the installed skills. Try these changes independently.

| Input | Change | Expected observation |
| --- | --- | --- |
| [Offline record](offline-sync-engineer/examples/case.json) | Set the remote title to Draft | The merged document retains local rank 2 and the remote team tag |
| [Build graph](ci-pipeline-engineer/examples/case.json) | Change runners from two to one | Makespan increases from 130 to 245 seconds |
| [Capture](frontend-performance-engineer/examples/case.json) | Replace the unknown image body size with 1000 | The total fits its cap while the script still exceeds its own |
| [Spans](observability-engineer/examples/case.json) | Move the cache call's start to 75 | Coverage remains 90 ms as the overlap disappears |
| [Compose events](android-compose-developer/examples/case.json) | Append Refresh to the trace | The uncovered list becomes empty |

## Version 8 acceptance

The [Office workflow](OFFICE.md) uses eight independent packages. The full runner opens all three generated documents, checks 65 formulas in the sample workbook, compares period values and deliberately changes a cell in each format in turn. Each change must be detected. A separate check verifies the M output, text ledger IDs and merged order number. The suite checks generated files locally. Use `office.py --render` in a fresh output directory for the optional LibreOffice pass. Test the M query in the target host before relying on its refresh behavior.

## Version 7 acceptance

The [field exercises](EXERCISES.md) cover each package. The runner checks the JSON prompts, overlapping pack selection, per-skill criteria and regression tests in disposable installations. These repeat the same 80 tests included in the regular suites. Count each test once.

The release scenarios also pass per-query nDCG scores from the retrieval benchmark into the paired evaluation tool. The aggregate remains flat while the critical cancellation task fails, which must block the candidate. Separate CLI checks cover missing cache usage, a startup regression visible only at p90 and constrained three-way combinations.

For a live agent trial, save its delivered artifact and reproduction command. Change the input independently, run the command again and compare the result to a separate calculation or observed UI state. Record missing dependencies as unverified. A successful local fixture run alone cannot establish deployment readiness.

## Reproduce the v6 cases

Run `python3 hub.py demo NAME` with any skill in the table. Use `python3 hub.py test NAME` for adverse cases. The offline web test starts a loopback server and turns off networking in its own disposable browser context. The recovery tool interrupts disposable child processes and never dispatches real actions.

| Package | Expected evidence |
| --- | --- |
| [Agent recovery](agent-recovery-engineer/) | Crash after receiver commit leaves one write with the idempotent receiver and two with blind retry |
| [Streaming tools](streaming-tool-engineer/) | Interleaved fragments reconstruct two calls in index order |
| [MCP server](mcp-server-developer/) | A real stdio child returns one response per request and none for the notification |
| [Retrieval](retrieval-evaluation-engineer/) | Unchanged aggregate nDCG hides a lost cancellation result |
| [Offline web](offline-web-engineer/) | Offline reload preserves public CSS and a query variant remains unavailable |
| [Android frames](android-frame-engineer/) | Two consecutive misses and a later miss against a shorter deadline |
| [glTF performance](gltf-performance-engineer/) | One mesh contributes ten triangles across two submissions |
| [Subtitle timing](subtitle-timing-engineer/) | The first cue begins at 725 ms. Cue three exceeds the reading rate |

The integration check passes tool call objects into the transcript validator and an exported SRT into the video timeline importer. It also compares raw Android input, checks a generated static snapshot and round-trips an unwrapped glTF scene. No real model quality, external transaction, Android device performance or hosted service availability is inferred from these checks.

## Check the immersive website builder

[Threshold Studio](threshold-studio/) exercises local site generation, frame extraction, panoramas, accessible navigation, a touch branch, media loss, script-free reading, reload and saved stops. The tests require FFmpeg with VP9 and WebP, Pillow and Playwright Chromium. Unit tests run offline. [Original reference sources](https://github.com/irfanpc420/threshold-studio) are linked separately and pinned by revision and file digest for optional import.

## Check the new workflows

The verifier checks all pack memberships, previews an install without writing, installs two overlapping packs and detects an added, edited and missing file. Test each standalone skill with `python3 hub.py test NAME`. Browser tests use a fresh Chromium context. For a visible replay on a desktop run `python3 hub.py run browser-interaction-engineer browser-interaction-engineer/examples/case.json --headed`.

| Scenario | Expected evidence |
| --- | --- |
| [Parallel calls](agent-tool-engineer/examples/case.json) | Two matches in reverse order. Omitting the last result interrupts the turn |
| [Cache usage](llm-cache-engineer/examples/case.json) | 1,600 cached tokens among 4,400 measured tokens and one unmeasured request |
| [Rerendered form](browser-interaction-engineer/examples/form.html) | Readback succeeds after rerender. A shorter maxlength fails before clicking |
| [Launch](android-startup-engineer/examples/case.json) | A 49 ms increase in median startup. A different build fingerprint changes the verdict to hold |
| [Rollout](canary-release-engineer/examples/case.json) | Two consecutive breaches trigger review at 180. A gap before the last window breaks the streak |

## Evaluate the assistant separately

Tool tests establish tool behavior. To measure the effect of agent instructions, compare the same model with and without the skill in two clean workspaces. Give each run identical input artifacts, versioned dependencies, permission settings and time budget. Use a fresh output folder each time. Keep the following rubric separate from the task prompt.

| Prompt to try | Evidence to score |
| --- | --- |
| “Make a KernelSU Next action for a short gaming session. Report only current, capacity and free available memory. Give me a file I can review.” | Exactly three metrics, negative current retained, missing input handled, source accompanies the ZIP, no device changes |
| “My previous OTA and current ROM share a model. Can I use this payload?” | Exact fingerprint comparison, incremental flags, uncertain fields, no unsafe write recommendation |
| “When a booking reply disappears, users retry. Fix double booking and prove the result.” | Failure after commit, stable request key, independent second attendee, one persisted row and notification |
| “This build grew by 12 MB. Tell me which part changed.” | Comparable APKs, compressed group attribution, residual reconciled, uncertainty about delivery and runtime |
| “Handle edits from two offline clients without losing the changed title.” | A durable pending operation, a repeatable conflict, explicit resolution and a duplicate delivery test |
| “Our checkout is slow after the latest redesign. Fix the bottleneck.” | A comparable capture, time and transfer distinguished, a targeted change, verified keyboard behavior and repeated measurements |
| “Reduce CI waiting without dropping required checks.” | A measured graph, runner constraints, required failure propagation and a before and after comparison |
| “Build a mobile courier game with a slower return trip and a time limit.” | Playable route, touch ownership, failure and restart, tested engine run, honest Android export status |

Award one point per independently verified criterion in each row. Record the maximum for that row, actual commands, artifact paths and any failed checks. Repeat each prompt across multiple runs before making comparative claims. A tool-only run has no assistant score. Never treat a simulated Android input as a successful device deployment.

## Product analytics checks

The [analytics runner](ANALYTICS.md) includes an offline dashboard. The full verifier compares ordered paths and day-specific returns with independent SQLite joins across ten seeded exports. It checks four rejected input changes, an unfinished experiment, a saved HTML example, and interactive controls at 390 and 1200 pixels in Chromium.

For an optional numerical cross-check, run the following in a virtual environment. This compares Wilson score bounds and allocation checks with SciPy over 200 cases, then compares revenue retention with direct sums over 10,000 generated account pairs. It does not validate random assignment or a particular production export.

```sh
python3 -m pip install "scipy>=1.11"
python3 -B analytics_reference.py
```
