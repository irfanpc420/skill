<p align="center"><img src="assets/hub.svg" width="100%" alt="Skill Hub · 80 developer skills for Codex and Hermes Agent"></p>

<p align="center">
  <a href="#quick-start"><strong>Quick start</strong></a> ·
  <a href="#skill-packs"><strong>Pick a pack</strong></a> ·
  <a href="#catalog"><strong>Catalog</strong></a> ·
  <a href="#combine-skills"><strong>Workflows</strong></a> ·
  <a href="EVALUATION.md"><strong>Verification</strong></a> ·
  <a href="https://github.com/irfanpc420/skill/archive/refs/heads/main.zip"><strong>Download ZIP</strong></a>
</p>

# Skill Hub

**80 standalone skills** for Codex and Hermes Agent. Each folder includes an English workflow, runnable source, example inputs, tests and Codex interface metadata. Install one skill or choose a set for your project.

> **Version 11** · 27 new skills · 15 packs · [Command binding](#bind-a-real-input) · [Small-model evidence](evaluation/README.md) · [80 exercises](EXERCISES.md)
>
> [Agent reliability](#agent-reliability) · [Data integrity](#data-integrity) · [Backend services](#backend-services) · [Web quality](#web-quality) · [Release assurance](#release-assurance)
>
> [Microsoft Office](OFFICE.md) · [Product analytics](ANALYTICS.md) · [OpenAPI checks](api-contract-engineer/README.md) · [Threshold Studio](threshold-studio/) · [Video production](video-production-studio/)

## Quick start

Use Python 3.10+ in a trusted checkout. Search the catalog, replay an offline tool conversation and install one skill. The sample needs no API key.

```sh
git clone https://github.com/irfanpc420/skill.git
cd skill
python3 hub.py list agent
python3 hub.py demo agent-tool-engineer
python3 hub.py install agent-tool-engineer --to ~/.agents/skills
```

| Destination | Example |
| --- | --- |
| Codex on Linux or macOS | `--to ~/.agents/skills` |
| Hermes Agent | `--to ~/.hermes/skills` or the active profile's skills folder |
| Codex for one project | `--to /path/to/project/.agents/skills` |
| Windows PowerShell | `py -3 hub.py install agent-tool-engineer --to "$HOME\.agents\skills"` |

Start a fresh session in your project and try a specific request.

> $agent-tool-engineer Reproduce the lost tool result in this local transcript. Fix the adapter and test out-of-order replies with fake tools.

## Bind a real input

Use `hub.py bind` when a host already knows the skill. It prints a JSON argument array, working directory and a specific result check. With no input it selects the bundled example. With inputs it resolves each path in the caller’s directory. It never launches the tool. Review the plan before passing its argv directly to a process API with the returned cwd and shell disabled.

```sh
python3 hub.py bind effect-journal-auditor
python3 hub.py bind agent-tool-engineer "agent-tool-engineer/examples/case.json"
python3 hub.py bind android-root-guide android-root-guide/examples/adb.json android-root-guide/examples/fastboot.json
python3 hub.py bind senior-web-developer --out ./new-browser-report
```

All 80 folders include a portable `agents/commands.json` with ordered inputs and the supported workflow. The web journey needs a fresh output path. Use trusted local fixtures, especially for browser and SQL tools. See each README for dependencies, companion files and optional modes. The metadata is a Skill Hub convention. Hosts that only read SKILL.md can still install each folder independently.

## Inspect one saved file

For smaller models, the host can pass a selected file directly to the hub. The hub chooses among 33 local tools and prints the selected name on stderr. Stdout contains the tool's JSON. No model or network connection is required.

```sh
python3 hub.py inspect telegram-delivery-engineer/examples/case.json
python3 hub.py inspect markdown-fidelity-engineer/examples/case.json
python3 hub.py inspect api-contract-engineer/examples/references.json
python3 hub.py inspect llm-cache-engineer/examples/case.json
python3 hub.py inspect agent-recovery-engineer/examples/case.json
python3 hub.py inspect streaming-tool-engineer/examples/stream.sse
python3 hub.py inspect android-frame-engineer/examples/case.json
```

For a raw Android log use `python3 hub.py inspect frames.txt --hz 120` with the captured rate. Inputs must be local files up to 32 MiB. The 27 new JSON tools accept up to 8 MiB each. JSON selection uses distinct top-level keys in the [routing table](hub.py), including route_cases, journal_events and context_blocks. Unknown or overlapping formats stop before dispatch. Use `hub.py run NAME` for explicit control. Inspect findings even after a successful exit.

## Practice and evaluation

Pick a [field exercise](EXERCISES.md) and give the printed prompt to an agent with the corresponding skill installed. Ask for baseline evidence, one changed input and a reproducible check. For example, switch one completion ID in a saved event stream and verify that the adapter refuses to assemble the two responses together.

```sh
python3 hub.py drill streaming-tool-engineer
python3 hub.py drill streaming-tool-engineer --answers --check
python3 hub.py drill --pack agents --json
python3 hub.py drill --all --answers --json
```

The command reads [the evaluator guide](EXERCISES.md) in the checkout. Only `--answers` prints the criteria. Install the selected package in a separate workspace and keep the guide with the evaluator. Use unseen inputs for comparisons because public examples and tests can suggest answers. `--check` runs each selected package’s decision tests in a fresh temporary installation. It returns 1 for a failure, timeout, skip or fewer than two tests. Use `python3 hub.py test NAME` to see detailed failures. Browser checks need the [test dependencies](EVALUATION.md). Use the agent's actual artifacts and an independent input to grade its work.

## Skill packs

| Explore by task | Pack name | Skills |
| --- | --- | ---: |
| [Agent reliability](#agent-reliability) | `agent-ops` | 7 |
| [Data integrity](#data-integrity) | `data-quality` | 5 |
| [Backend services](#backend-services) | `services` | 5 |
| [Web quality](#web-quality) | `web-qa` | 5 |
| [Release assurance](#release-assurance) | `rollouts` | 5 |
| [Product analytics](#product-analytics) | `analytics` | 5 |
| [Microsoft Office](#microsoft-office) | `office` | 8 |
| [Agents and browsers](#agents-and-browsers) | `agents` | 8 |
| [Video production](#video-production) | `video` | 4 |
| [Web and design](#web-and-design) | `web` | 7 |
| [Android apps and games](#android-apps-and-games) | `android` | 6 |
| [Device diagnostics](#device-diagnostics) | `device` | 3 |
| [Backend and data](#backend-and-data) | `backend` | 6 |
| [Build and delivery](#build-and-delivery) | `delivery` | 6 |
| [Operations](#operations) | `operations` | 3 |

Preview a pack, install it and compare the installation with your checkout. Use a directory where the selected skills are absent. Multiple `--pack` flags share one copy of overlapping skills.

```sh
python3 hub.py packs
python3 hub.py install --pack web --to ~/.agents/skills --dry-run
python3 hub.py install --pack web --to ~/.agents/skills
python3 hub.py status --pack web --to ~/.agents/skills
```

**Updating an older installation** · Check `status` after updating the checkout. It reports missing, changed and extra file counts, and exits 1 on differences. Compare local edits before moving the old folder to a backup outside the skills directory. Reinstall the selected folders and run `status` again. The installer preserves existing copies. Both commands ignore common caches and environment files. A difference can come from either side.

## Use your own files

Run a skill from any working directory by calling the hub with its full path. Input paths are relative to the current working directory. The following examples run from the repository root using checked-in files.

```sh
python3 hub.py run accessibility-engineer --files senior-web-developer/examples/form.html
python3 hub.py run frontend-performance-engineer --files web-android-reverse-engineering/examples/before.har
python3 hub.py run android-3d-game-developer android-3d-game-developer/examples/frames.csv --fps 60
python3 hub.py run offline-sync-engineer offline-sync-engineer/examples/case.json
```

Use `python3 hub.py run NAME` to see the selected tool's arguments. Use `python3 hub.py list --json` for a machine-readable catalog. Review any SQL and other executable inputs first. Keep captures private.

Install several skills together with one command. A detected destination conflict stops the batch before any copies start. A disk or permission error during copying may leave a partial install.

```sh
python3 hub.py install android-compose-developer android-localization-engineer offline-sync-engineer --to ~/.agents/skills
```

## Catalog

### Agent reliability

| Skill | Use it to | Example |
| --- | --- | --- |
| [Agent Routing Engineer](agent-routing-engineer/) | Compare tool exposure against explicit per-turn permissions | [JSON](agent-routing-engineer/examples/case.json) |
| [Effect Journal Auditor](effect-journal-auditor/) | Reconstruct writes and detect stale observations after restart | [JSON](effect-journal-auditor/examples/case.json) |
| [Telegram Delivery Engineer](telegram-delivery-engineer/) | Replay update claims, completion order and final delivery | [JSON](telegram-delivery-engineer/examples/case.json) |
| [Markdown Fidelity Engineer](markdown-fidelity-engineer/) | Compare literal code and arithmetic across rendered messages | [JSON](markdown-fidelity-engineer/examples/case.json) |
| [Context Budget Engineer](context-budget-engineer/) | Keep tool exchanges intact within a measured context window | [JSON](context-budget-engineer/examples/case.json) |
| [Multi-Agent Scheduler](multi-agent-scheduler/) | Schedule independent work while serializing shared edits | [JSON](multi-agent-scheduler/examples/case.json) |
| [Model Routing Analyst](model-routing-analyst/) | Compare matched model runs under hard cost and latency limits | [JSON](model-routing-analyst/examples/case.json) |

### Data integrity

| Skill | Use it to | Example |
| --- | --- | --- |
| [Schema Drift Engineer](schema-drift-engineer/) | Compare field types, missing values and new nulls in JSON exports | [JSON](schema-drift-engineer/examples/case.json) |
| [SCD History Engineer](scd-history-engineer/) | Locate overlapping history intervals and ambiguous as-of joins | [JSON](scd-history-engineer/examples/case.json) |
| [Data Lineage Engineer](data-lineage-engineer/) | Trace changed datasets to downstream reports and owners | [JSON](data-lineage-engineer/examples/case.json) |
| [Inventory Ledger Auditor](inventory-ledger-auditor/) | Reconcile on-hand stock, reservations and shipments | [JSON](inventory-ledger-auditor/examples/case.json) |
| [Forecast Backtest Analyst](forecast-backtest-analyst/) | Check forecast leakage and compare errors by horizon | [JSON](forecast-backtest-analyst/examples/case.json) |

### Backend services

| Skill | Use it to | Example |
| --- | --- | --- |
| [HTTP Retry Engineer](http-retry-engineer/) | Bound retries by replay safety, deadlines and Retry-After | [JSON](http-retry-engineer/examples/case.json) |
| [Rate Limit Engineer](rate-limit-engineer/) | Replay shared and per-tenant token buckets with exact refill | [JSON](rate-limit-engineer/examples/case.json) |
| [Webhook Delivery Auditor](webhook-delivery-auditor/) | Distinguish repeated events from conflicting versions and gaps | [JSON](webhook-delivery-auditor/examples/case.json) |
| [Pagination Contract Engineer](pagination-contract-engineer/) | Find cursor loops, duplicate rows and missing snapshot items | [JSON](pagination-contract-engineer/examples/case.json) |
| [Connection Pool Engineer](connection-pool-engineer/) | Replay FIFO connection demand under a database-wide cap | [JSON](connection-pool-engineer/examples/case.json) |

### Web quality

| Skill | Use it to | Example |
| --- | --- | --- |
| [Redirect Map Engineer](redirect-map-engineer/) | Trace redirects to final routes and identify broken chains | [JSON](redirect-map-engineer/examples/case.json) |
| [Web Vitals Analyst](web-vitals-analyst/) | Measure p75 LCP, INP and CLS by page and device class | [JSON](web-vitals-analyst/examples/case.json) |
| [Responsive Layout Engineer](responsive-layout-engineer/) | Locate horizontal clipping and overlapping controls by viewport | [JSON](responsive-layout-engineer/examples/case.json) |
| [Keyboard Focus Engineer](keyboard-focus-engineer/) | Replay modal tab order, reverse navigation and focus restoration | [JSON](keyboard-focus-engineer/examples/case.json) |
| [Localization Catalog Engineer](localization-catalog-engineer/) | Audit named placeholders and fallback keys across locales | [JSON](localization-catalog-engineer/examples/case.json) |

### Release assurance

| Skill | Use it to | Example |
| --- | --- | --- |
| [Flaky Test Analyst](flaky-test-analyst/) | Separate first-run failures, retry masking and outcome flips | [JSON](flaky-test-analyst/examples/case.json) |
| [Artifact Reproducibility Engineer](artifact-reproducibility-engineer/) | Compare two build manifests and isolate packaging drift | [JSON](artifact-reproducibility-engineer/examples/case.json) |
| [Migration Rollout Engineer](migration-rollout-engineer/) | Check mixed-version reads, writes and rollback compatibility | [JSON](migration-rollout-engineer/examples/case.json) |
| [Feature Flag Engineer](feature-flag-engineer/) | Audit progressive rollout cohorts and emergency shutoff behavior | [JSON](feature-flag-engineer/examples/case.json) |
| [Backup Restore Auditor](backup-restore-auditor/) | Measure restore time, data loss and missing recovery checks | [JSON](backup-restore-auditor/examples/case.json) |

### Product analytics

[Build an offline review](ANALYTICS.md) using three CSV exports. The default run needs only Python 3.10+. Open the resulting `index.html` and compare the counts with `report.json`.

```sh
python3 analytics.py --out ../product-review
python3 hub.py install --pack analytics --to ~/.agents/skills
python3 hub.py drill --pack analytics --check
```

| Skill | Use it when | Working example |
| --- | --- | --- |
| [Event Log Auditor](event-log-auditor/) | Check event coverage, retries and outages | [CSV](event-log-auditor/examples/events.csv) |
| [Conversion Funnel Engineer](conversion-funnel-engineer/) | Measure ordered conversion and stage losses | [CSV](conversion-funnel-engineer/examples/events.csv) |
| [Cohort Retention Analyst](cohort-retention-analyst/) | Separate observed returns from pending days | [CSV](cohort-retention-analyst/examples/events.csv) |
| [A/B Test Analyst](ab-test-analyst/) | Check allocation and quantify binary lift | [CSV](ab-test-analyst/examples/experiment.csv) |
| [Recurring Revenue Analyst](recurring-revenue-analyst/) | Reconcile MRR movements and retention | [CSV](recurring-revenue-analyst/examples/mrr.csv) |

### Microsoft Office

Install the [Office dependencies](requirements-office.txt) in a Python virtual environment. [Run the complete local workflow](OFFICE.md) or choose one standalone package.

```sh
python3 -m pip install -r requirements-office.txt
python3 hub.py install --pack office --to ~/.agents/skills
python3 hub.py drill --pack office --check
```

| Skill | Use it when | Working example |
| --- | --- | --- |
| [Excel Model Studio](excel-model-studio/) | Forecast and stress-test an operating plan | [Case](excel-model-studio/examples/case.json) |
| [Excel Formula Auditor](excel-formula-auditor/) | Find hidden spreadsheet formula changes | [Case](excel-formula-auditor/examples/case.json) |
| [Excel Reconciliation Engineer](excel-reconciliation-engineer/) | Reconcile ledgers into an exception workbook | [Case](excel-reconciliation-engineer/examples/case.json) |
| [Power Query Engineer](power-query-engineer/) | Compile typed, repeatable CSV imports | [Case](power-query-engineer/examples/case.json) |
| [PowerPoint Story Studio](powerpoint-story-studio/) | Publish an editable decision deck | [Case](powerpoint-story-studio/examples/case.json) |
| [PowerPoint Layout Auditor](powerpoint-layout-auditor/) | Check deck geometry and presentation readiness | [Case](powerpoint-layout-auditor/examples/case.json) |
| [Word Report Studio](word-report-studio/) | Build a structured decision memo | [Case](word-report-studio/examples/case.json) |
| [Word Template Engineer](word-template-engineer/) | Fill styled Word templates without rebuilding them | [Case](word-template-engineer/examples/case.json) |

### Agents and browsers

| Skill | Use it when | Working example |
| --- | --- | --- |
| [Agent Recovery Engineer](agent-recovery-engineer/) | Recover interrupted tool effects without duplicate writes | [Crash matrix](agent-recovery-engineer/examples/case.json) |
| [Streaming Tool Engineer](streaming-tool-engineer/) | Reassemble interleaved SSE tool calls and reject partial turns | [Interleaved SSE](streaming-tool-engineer/examples/case.json) |
| [MCP Server Developer](mcp-server-developer/) | Build and test a local MCP server over standard input | [Working stdio server](mcp-server-developer/examples/case.json) |
| [Retrieval Evaluation Engineer](retrieval-evaluation-engineer/) | Compare lexical and hybrid search on judged queries | [Hybrid ranking replay](retrieval-evaluation-engineer/examples/case.json) |
| [Agent Tool Engineer](agent-tool-engineer/) | Find missing replies and malformed tool arguments | [Parallel calls](agent-tool-engineer/examples/case.json) |
| [LLM Cache Engineer](llm-cache-engineer/) | Measure observed prompt reuse by provider and model | [Cache coverage](llm-cache-engineer/examples/case.json) |
| [Browser Interaction Engineer](browser-interaction-engineer/) | Verify clicks and typed values after DOM updates | [Draft editor](browser-interaction-engineer/examples/case.json) |
| [AI Evaluation Engineer](ai-evaluation-engineer/) | Check whether an assistant change hurt critical tasks | [Paired evaluation](ai-evaluation-engineer/examples/case.json) |

### Video production

| Skill | Use it when | Working example |
| --- | --- | --- |
| [Subtitle Timing Engineer](subtitle-timing-engineer/) | Correct subtitle drift and export timed SRT or WebVTT | [Piecewise caption sync](subtitle-timing-engineer/examples/case.json) |
| [Video Production Studio](video-production-studio/) | Generate original motion, cut footage, mix dialogue and verify exports | [First Light](video-production-studio/examples/case.json) |

The video pack also includes [Design System Engineer](design-system-engineer/) and [Accessibility Engineer](accessibility-engineer/) for consistent colors and accessible video player controls. Run `python3 hub.py demo video-production-studio` to preview the timeline. See [setup](video-production-studio/README.md) before rendering.

```sh
python3 hub.py run video-production-studio render video-production-studio/examples/case.json --out ../first-light
```

### Web and design

| Skill | Use it when | Working example |
| --- | --- | --- |
| [Offline Web Engineer](offline-web-engineer/) | Build a public offline shell and test network loss | [Offline reload](offline-web-engineer/examples/case.json) |
| [Threshold Studio](threshold-studio/) | Build interactive walk-in sites from video, panoramas or procedural scenes | [Vesper pavilion](https://github.com/irfanpc420/threshold-studio/tree/main/vesper) |
| [Senior Web Developer](senior-web-developer/) | Connect responsive UI, API and persistent storage | [Lost booking response](senior-web-developer/examples/workshop.py) |
| [Accessibility Engineer](accessibility-engineer/) | Repair label associations, ARIA and keyboard flow | [Broken references](accessibility-engineer/examples/case.json) |
| [Frontend Performance Engineer](frontend-performance-engineer/) | Find script weight regressions from local HAR files | [Body byte budgets](frontend-performance-engineer/examples/case.json) |
| [Design System Engineer](design-system-engineer/) | Share semantic colors across web and Android | [Contrast and theme export](design-system-engineer/examples/case.json) |

This pack also includes [Browser Interaction Engineer](browser-interaction-engineer/).

### Android apps and games

| Skill | Use it when | Working example |
| --- | --- | --- |
| [Android Frame Engineer](android-frame-engineer/) | Locate missed Android frame deadlines in gfxinfo captures | [Frame deadline bursts](android-frame-engineer/examples/case.json) |
| [glTF Performance Engineer](gltf-performance-engineer/) | Budget glTF and GLB geometry across scene instances | [Scene geometry budget](gltf-performance-engineer/examples/case.json) |
| [Android Compose Developer](android-compose-developer/) | Build Kotlin UI state, retry and lifecycle handling | [Reducer trace](android-compose-developer/examples/case.json) |
| [Android Localization Engineer](android-localization-engineer/) | Review strings, plural rules and format arguments | [Resource comparison](android-localization-engineer/examples/case.json) |
| [Android Startup Engineer](android-startup-engineer/) | Review AndroidX startup latency by device and build | [Matched runs](android-startup-engineer/examples/case.json) |
| [Android 3D Game Developer](android-3d-game-developer/) | Prototype gameplay and measure frame pacing | [Play Tide Relay](android-3d-game-developer/README.md#play-tide-relay) |

### Device diagnostics

| Skill | Use it when | Working example |
| --- | --- | --- |
| [Android Root Guide](android-root-guide/) | Check a device build, troubleshoot boot or compare firmware | [OTA comparison](android-root-guide/scripts/ota_check.py) |
| [Rooted Android Driver Engineer](rooted-android-driver-engineer/) | Create KernelSU actions and develop platform drivers | [Profile compiler](rooted-android-driver-engineer/scripts/profile.py) |
| [Web & Android Reverse Engineering](web-android-reverse-engineering/) | Analyze authorized builds and resolve source positions | [APK size changes](web-android-reverse-engineering/scripts/apk_delta.py) |

### Backend and data

| Skill | Use it when | Working example |
| --- | --- | --- |
| [API Contract Engineer](api-contract-engineer/) | Evolve endpoints while supporting older clients | [OpenAPI diff](api-contract-engineer/examples/case.json) |
| [Job Queue Engineer](job-queue-engineer/) | Debug retries and competing workers | [Expired lease replay](job-queue-engineer/examples/case.json) |
| [PostgreSQL Query Engineer](postgres-query-engineer/) | Check estimates and loops in exported query plans | [Nested loop analysis](postgres-query-engineer/examples/case.json) |
| [Offline Sync Engineer](offline-sync-engineer/) | Preserve simultaneous changes when clients reconnect | [Three-way merge](offline-sync-engineer/examples/case.json) |
| [SQLite Migration Engineer](sqlite-migration-engineer/) | Test schema changes on a disposable database | [Up, down, up](sqlite-migration-engineer/examples/case.json) |
| [Data Pipeline Engineer](data-pipeline-engineer/) | Validate CSV imports and reconcile rejected records | [Typed order import](data-pipeline-engineer/examples/case.json) |

### Build and delivery

| Skill | Use it when | Working example |
| --- | --- | --- |
| [Python Architecture Engineer](python-architecture-engineer/) | Untangle modules and estimate change impact | [Local AST scanner](python-architecture-engineer/scripts/scan.py) |
| [CLI Tool Developer](cli-tool-developer/) | Implement streaming commands and predictable exits | [JSONL projection](cli-tool-developer/scripts/filter_rows.py) |
| [Dependency Review Engineer](dependency-review-engineer/) | Compare npm lockfiles and review new lifecycle hooks | [Nested dependencies](dependency-review-engineer/examples/case.json) |
| [Test Automation Engineer](test-automation-engineer/) | Reduce device and browser combinations | [Pairwise matrix](test-automation-engineer/examples/case.json) |
| [CI Pipeline Engineer](ci-pipeline-engineer/) | Model worker contention before changing a build | [Critical path](ci-pipeline-engineer/examples/case.json) |
| [Release Engineer](release-engineer/) | Package reviewed files into reproducible builds | [ZIP packer](release-engineer/scripts/pack.py) |

### Operations

| Skill | Use it when | Working example |
| --- | --- | --- |
| [Observability Engineer](observability-engineer/) | Find uncovered request time and overlapping spans | [Span timeline](observability-engineer/examples/case.json) |
| [Reliability Engineer](reliability-engineer/) | Explain latency and service-level objective misses | [Request budget](reliability-engineer/examples/case.json) |
| [Canary Release Engineer](canary-release-engineer/) | Review error changes before increasing traffic | [Rollout windows](canary-release-engineer/examples/case.json) |

## Combine skills

**Agent release rehearsal.** Start from the same labeled request IDs. Inspect the tool menu with [Agent Routing](agent-routing-engineer/), check a completed call with [Agent Tool](agent-tool-engineer/), then trace a lost reply with [Effect Journal](effect-journal-auditor/). Use receiver-confirmed outcomes in the [model comparison](model-routing-analyst/). A valid transcript can still have an unconfirmed effect.

**Service migration.** Review [mixed versions](migration-rollout-engineer/), simulate [pool demand](connection-pool-engineer/) at peak replica count, then check [flag exposure](feature-flag-engineer/) and [restore readiness](backup-restore-auditor/). Match each artifact to the release revision.


| Goal | Suggested order | Acceptance check |
| --- | --- | --- |
| Recover a lost tool reply | Streaming tools → Agent tool → Agent recovery | Reassemble both calls, reconcile results by ID and count durable writes after restart |
| Publish a captioned spot | Subtitle timing → Video production | Check the first and last word, cue boundaries and the decoded export |
| Investigate a slow 3D app | glTF performance → Android games → Android frames | Match asset complexity to a repeatable scene and use the renderer's own timeline for native surfaces |
| Debug an agent turn | Tool calls → Browser actions → Cache → AI evaluation | Match result IDs, verify the saved state and report cache coverage with task quality |
| Review a deployment | CI pipeline → Release → Canary → Observability | Check rollout labels, matched traffic and a recovery window |
| Review a checkout redesign | Web → Accessibility → Frontend performance | Keep keyboard focus through an error and compare cold transfer |
| Diagnose slow order lookups | Observability → PostgreSQL → Reliability | Explain overlapping calls and compare p99 after verifying result equivalence |
| Upgrade a Node.js app | Dependency review → CI pipeline → Release | Inspect lifecycle changes, preserve required checks and compare build outputs |
| Build an offline Android app | Compose → SQLite → Offline sync → Localization | Restore a draft after restart and verify a migration round trip |
| Ship a booking service | API contract → Web → Job queue → Reliability | Lose a reply after commit and prove one booking and one job remain |
| Maintain a Python CLI | Architecture → CLI → Release | Trace affected imports, exercise stdin and compare two builds |
| Review a mobile release | Reverse engineering → Test automation → Release | Reconcile APK size changes and select representative devices |

## Verify your installation

```sh
python3 hub.py list
python3 hub.py test job-queue-engineer
python3 verify.py --report results.json
```

The full [verification runner](verify.py) needs the [Office packages](requirements-office.txt), a POSIX shell, Python, Pillow, Playwright, Chromium, Godot 4, NumPy, FFmpeg and ffprobe. Read [setup and evaluation tasks](EVALUATION.md) first. The eight v6 tools use the Python standard library for their sample runs. The offline web integration suite also needs Chromium and Playwright. The browser action demo requires Playwright and Chromium. Some samples intentionally contain regressions. A successful process means the analysis ran. Inspect the reported findings.

<details>
<summary><strong>Adding a skill or upgrading the original Android installation</strong></summary>

Create one top-level folder using the same name as the YAML metadata. Include `SKILL.md`, `README.md`, `agents/openai.yaml`, `agents/commands.json`, self-contained examples and tests. Add a group in [packs.json](packs.json) or join an existing one. Add a catalog row and ensure `hub.py demo` works without external credentials. Keep the hub root free of `SKILL.md`.

If the original single-skill repository is still cloned inside your agent's skills directory, move that checkout outside the directory first. Preserve local edits, update your clone and install individual folders from the current hub.

</details>

[MIT License](LICENSE) · [Report an issue](https://github.com/irfanpc420/skill/issues)
