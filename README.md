# Skill Hub

Independent skills for [Hermes Agent](https://github.com/NousResearch/hermes-agent) and other assistants that read `SKILL.md`. Each folder contains one complete skill, its instructions and its supporting files.

[Download the collection](https://github.com/irfanpc420/skill/archive/refs/heads/main.zip) · [Installation](#installation) · [Adding a skill](#adding-a-skill)

## Catalog

| Skill | Use it for | Start here |
| --- | --- | --- |
| [Android Root Guide](android-root-guide/) | OnePlus 11 and other Android devices. Check firmware, unlock or relock, install a root manager and recover from failed boots. | [Agent instructions](android-root-guide/SKILL.md) · [Device checks](android-root-guide/references/host.md) |
| [Senior Web Developer](senior-web-developer/) | Build and verify full-stack sites. Run browser journeys, visual regressions and transactional database tests. | [Agent instructions](senior-web-developer/SKILL.md) · [Engineering playbook](senior-web-developer/references/engineering.md) |
| [Web & Android Reverse Engineering](web-android-reverse-engineering/) | Trace minified frames, compare HAR captures and APKs, and reconstruct cross-platform behavior from authorized artifacts. | [Agent instructions](web-android-reverse-engineering/SKILL.md) · [Offline labs](web-android-reverse-engineering/README.md#run-the-labs) |
| [Android 3D Game Developer](android-3d-game-developer/) | Build realistic mobile 3D games in Godot, Unity or Unreal. | [Codex setup](android-3d-game-developer/README.md) · [Gameplay](android-3d-game-developer/references/production.md) |
| [Rooted Android Driver Engineer](rooted-android-driver-engineer/) | Develop KernelSU Next and KernelSU action modules, native helpers and Linux platform drivers. | [Build tools](rooted-android-driver-engineer/README.md) · [Driver lab](rooted-android-driver-engineer/references/lab.md) |

## Try the executable workflows

| Start with | What to run | Evidence |
| --- | --- | --- |
| A phone report and a current-build OTA | [OTA comparison](android-root-guide/README.md#check-an-ota-file) | Discrepancies and remaining checks before image selection |
| A custom KernelSU measurement profile | [Profile compiler](rooted-android-driver-engineer/README.md#measurement-profiles) | Editable source and a manager ZIP with two entries |
| A game idea | [Tide Relay](android-3d-game-developer/README.md#play-tide-relay) | Playable Godot project with a physics regression test |
| A failed booking response | [Two-browser workshop](senior-web-developer/README.md#live-workshop) | Actual HTTP requests and final SQLite state |
| A larger Android release | [Release attribution](web-android-reverse-engineering/README.md#release-attribution) | A byte breakdown including archive overhead |

Run `python3 -B verify.py` to check the collection. See [setup and evaluation tasks](EVALUATION.md) for prerequisites and what these results mean.

## Installation

1. Extract the ZIP above, or run `git clone https://github.com/irfanpc420/skill.git skill-hub` outside your agent's skills directory.
2. Copy each desired skill folder into `~/.agents/skills/` for personal Codex use or the active Hermes profile's `skills` directory. Preserve any local edits before updating an existing installation. Keep each folder's full contents together.
3. Start a new session. Ask the agent to load the skill by its folder name and describe which reference it would use for your task.

With all five skills installed, the default Hermes layout looks like this.

```text
~/.hermes/skills/
├── android-3d-game-developer/
│   ├── SKILL.md
│   └── …
├── android-root-guide/
│   ├── SKILL.md
│   └── …
├── rooted-android-driver-engineer/
│   ├── SKILL.md
│   └── …
├── senior-web-developer/
│   ├── SKILL.md
│   └── …
└── web-android-reverse-engineering/
    ├── SKILL.md
    └── …
```

**Upgrading an older Android installation** — If you cloned this repository directly into `~/.hermes/skills/android-root-guide`, move that clone outside the skills directory first. Preserve any local edits. Update your clone there, then copy its inner `android-root-guide` folder into the skills directory. This keeps the catalog and other skills out of the Android installation.

## Adding a skill

Create a top-level directory with a lowercase, hyphenated name. Match it to the `name` in the skill's YAML front matter. Include a short README with examples and prerequisites. Keep all links required by the agent inside that directory, check the examples and add a row to the catalog. Leave the hub root free of `SKILL.md` so agents can discover each skill separately.

[MIT License](LICENSE)
