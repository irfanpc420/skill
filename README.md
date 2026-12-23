<p align="center"><img src="assets/hub.svg" width="100%" alt="Skill Hub · 25 developer skills for Codex and Hermes Agent"></p>

<p align="center">
  <a href="#quick-start"><strong>Quick start</strong></a> ·
  <a href="#catalog"><strong>Skill catalog</strong></a> ·
  <a href="#combine-skills"><strong>Workflows</strong></a> ·
  <a href="EVALUATION.md"><strong>Verification</strong></a> ·
  <a href="https://github.com/irfanpc420/skill/archive/refs/heads/main.zip"><strong>Download ZIP</strong></a>
</p>

# Skill Hub

**25 standalone skills** for Codex and Hermes Agent. Build Android apps, ship web services, test releases and investigate failures with an AI coding agent. Each folder is an independent English-language skill with instructions, source and tests. Try the tools locally before installing them.

## Quick start

Use Python 3.10+ in a trusted checkout. These commands search for Android skills, run a local sample and install just the Compose skill for Codex.

```sh
git clone https://github.com/irfanpc420/skill.git
cd skill
python3 hub.py list android
python3 hub.py demo android-compose-developer
python3 hub.py install android-compose-developer --to ~/.agents/skills
```

For Hermes use `--to ~/.hermes/skills` or the active profile's skills directory. For project-only Codex use `--to /path/to/project/.agents/skills`. On Windows use `py -3` and an explicit destination. The [installer](hub.py) preserves existing installations. Back up local edits and move the previous copy aside before upgrading.

Start a fresh session in your project and try a specific request.

> $android-compose-developer Inspect this app's navigation. Add a retryable loading screen, keep its state across rotation and run the matching tests. Tell me what still needs a physical device.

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

### Product and interface

| Skill | Use it when | Working example |
| --- | --- | --- |
| [Android Compose Developer](android-compose-developer/) | Build Kotlin UI state, retry and lifecycle handling | [Reducer trace](android-compose-developer/examples/case.json) |
| [Android Localization Engineer](android-localization-engineer/) | Review strings, plural rules and format arguments | [Resource comparison](android-localization-engineer/examples/case.json) |
| [Senior Web Developer](senior-web-developer/) | Connect responsive UI, API and persistent storage | [Lost booking response](senior-web-developer/examples/workshop.py) |
| [Frontend Performance Engineer](frontend-performance-engineer/) | Find script weight regressions from local HAR files | [Body byte budgets](frontend-performance-engineer/examples/case.json) |
| [Accessibility Engineer](accessibility-engineer/) | Repair label associations, ARIA and keyboard flow | [Broken references](accessibility-engineer/examples/case.json) |
| [Design System Engineer](design-system-engineer/) | Share semantic colors across web and Android | [Contrast and theme export](design-system-engineer/examples/case.json) |
| [Android 3D Game Developer](android-3d-game-developer/) | Prototype gameplay and measure frame pacing | [Play Tide Relay](android-3d-game-developer/README.md#play-tide-relay) |

### Android systems

| Skill | Use it when | Working example |
| --- | --- | --- |
| [Android Root Guide](android-root-guide/) | Check a device build, troubleshoot boot or compare firmware | [OTA comparison](android-root-guide/scripts/ota_check.py) |
| [Rooted Android Driver Engineer](rooted-android-driver-engineer/) | Create KernelSU actions and develop platform drivers | [Profile compiler](rooted-android-driver-engineer/scripts/profile.py) |
| [Web & Android Reverse Engineering](web-android-reverse-engineering/) | Analyze authorized builds and resolve source positions | [APK size changes](web-android-reverse-engineering/scripts/apk_delta.py) |

### APIs, services and data

| Skill | Use it when | Working example |
| --- | --- | --- |
| [API Contract Engineer](api-contract-engineer/) | Evolve endpoints while supporting older clients | [OpenAPI diff](api-contract-engineer/examples/case.json) |
| [SQLite Migration Engineer](sqlite-migration-engineer/) | Test schema changes on a disposable database | [Up, down, up](sqlite-migration-engineer/examples/case.json) |
| [PostgreSQL Query Engineer](postgres-query-engineer/) | Check estimates and loops in exported query plans | [Nested loop analysis](postgres-query-engineer/examples/case.json) |
| [Job Queue Engineer](job-queue-engineer/) | Debug retries and competing workers | [Expired lease replay](job-queue-engineer/examples/case.json) |
| [Offline Sync Engineer](offline-sync-engineer/) | Preserve simultaneous changes when clients reconnect | [Three-way merge](offline-sync-engineer/examples/case.json) |
| [Data Pipeline Engineer](data-pipeline-engineer/) | Validate CSV imports and reconcile rejected records | [Typed order import](data-pipeline-engineer/examples/case.json) |

### Tooling and architecture

| Skill | Use it when | Working example |
| --- | --- | --- |
| [Python Architecture Engineer](python-architecture-engineer/) | Untangle modules and estimate change impact | [Local AST scanner](python-architecture-engineer/scripts/scan.py) |
| [CLI Tool Developer](cli-tool-developer/) | Implement streaming commands and predictable exits | [JSONL projection](cli-tool-developer/scripts/filter_rows.py) |
| [Dependency Review Engineer](dependency-review-engineer/) | Compare npm lockfiles and review new lifecycle hooks | [Nested dependencies](dependency-review-engineer/examples/case.json) |
| [Release Engineer](release-engineer/) | Package reviewed files into reproducible builds | [ZIP packer](release-engineer/scripts/pack.py) |
| [CI Pipeline Engineer](ci-pipeline-engineer/) | Model worker contention before changing a build | [Critical path](ci-pipeline-engineer/examples/case.json) |

### Quality and operations

| Skill | Use it when | Working example |
| --- | --- | --- |
| [Test Automation Engineer](test-automation-engineer/) | Reduce device and browser combinations | [Pairwise matrix](test-automation-engineer/examples/case.json) |
| [Reliability Engineer](reliability-engineer/) | Explain latency and service-level objective misses | [Request budget](reliability-engineer/examples/case.json) |
| [Observability Engineer](observability-engineer/) | Find uncovered request time and overlapping spans | [Span timeline](observability-engineer/examples/case.json) |
| [AI Evaluation Engineer](ai-evaluation-engineer/) | Check whether an assistant change hurt critical tasks | [Paired evaluation](ai-evaluation-engineer/examples/case.json) |

## Combine skills

| Goal | Suggested order | Acceptance check |
| --- | --- | --- |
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

The full [verification runner](verify.py) needs a POSIX shell, Python, Pillow, Playwright, Chromium and Godot 4. Read [setup and evaluation tasks](EVALUATION.md) first. The twenty JSON case tools need only Python's standard library. Some samples intentionally contain regressions. A successful process means the analysis ran. Inspect the reported findings.

<details>
<summary><strong>Adding a skill or upgrading the original Android installation</strong></summary>

Create one top-level folder using the same name as the YAML metadata. Include `SKILL.md`, `README.md`, `agents/openai.yaml`, self-contained examples and tests. Add a catalog row and ensure `hub.py demo` works without external credentials. Keep the hub root free of `SKILL.md`.

If the original single-skill repository is still cloned inside your agent's skills directory, move that checkout outside the directory first. Preserve local edits, update your clone and install individual folders from the current hub.

</details>

[MIT License](LICENSE) · [Report an issue](https://github.com/irfanpc420/skill/issues)
