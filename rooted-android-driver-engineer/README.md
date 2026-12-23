# Rooted Android Driver Engineer

Develop custom modules and drivers for an already rooted Android device. Start with the requested behavior and build at the appropriate layer. The complete skill includes a deterministic manager ZIP builder, three action templates, a Linux C platform driver, an offline ELF checker and host tests.

[Agent workflow](SKILL.md) · [Target intake](references/target.md) · [KernelSU modules](references/modules.md) · [NDK integration](references/native.md) · [Kernel development](references/kernel.md) · [Virtual driver lab](references/lab.md)

## Measurement profiles

Create a custom manager action in a new directory. From this folder run the following.

```sh
python3 scripts/profile.py examples/gaming.json my-report
```

Edit a copy of [the profile](examples/gaming.json) to choose a lowercase ID, revision, 1–10 samples, a 1–5 second interval and 1–12 metric ranges. Increase the revision for an update. The [compiler](scripts/profile.py) accepts only known metrics and validated integers. It emits editable source, a canonical profile, a two-entry manager ZIP and the ZIP digest. Review the generated script before installing the **inner** ZIP. The outer skill archive belongs on the computer.

Use `battery_pct`, `battery_deci_c`, `voltage_uv`, `current_ua`, `available_kib`, `cpu_policy0_khz` through `cpu_policy15_khz` or `pulse_count`. Check vendor units, current sign and actual policy indices before interpreting the sample. Example ranges are reporting thresholds, never charging or thermal controls. Each row reports sample index, metric, value and `ok`, `outside` or `missing`. No raw commands or arbitrary paths are accepted. The manager must support on-demand actions.

## Install in VS Code or Hermes

Extract the [Skill Hub archive](https://github.com/irfanpc420/skill/archive/refs/heads/main.zip). Copy the entire `rooted-android-driver-engineer` folder into one of these locations.

| Host | Destination |
| --- | --- |
| VS Code with Codex on Ubuntu | `~/.agents/skills/rooted-android-driver-engineer/` |
| Project-local Codex | `.agents/skills/rooted-android-driver-engineer/` inside the project |
| Default Hermes profile | `~/.hermes/skills/rooted-android-driver-engineer/` |

Keep SKILL.md directly inside that folder. Start a fresh session. Open a separate project directory and ask the agent to work there.

> $rooted-android-driver-engineer I use a OnePlus 11 with KernelSU Next. Create an on-demand module that reports battery and CPU policy data with units, compares missing readings correctly and never changes charging limits. Test with mocks, produce a manager ZIP and explain the device checks before installation.

> $rooted-android-driver-engineer Build a lab driver and action client from the virtual pulse example. Inspect my kernel source and matching build outputs. Report which ARM64 compatibility checks are still blocked. Do not install anything.

## Build an action ZIP

**The skill archive goes on the computer. Only the separate action ZIP goes into a compatible root manager.** The examples target the action format in KernelSU Next and KernelSU. Check the actual installed release before use.

Run from this folder with Python 3.10+ on Linux, macOS or Windows. On Windows use `py -3` instead of `python3`. Shell tests need a POSIX host such as Ubuntu or WSL. Use new filenames to avoid replacing an existing build.

```sh
python3 -m unittest discover -s tests -v
python3 scripts/module_tool.py build diagnostics snapshot.zip
python3 scripts/module_tool.py verify diagnostics snapshot.zip
```

The [builder](scripts/module_tool.py) packages one action per ZIP. Choose the relevant profile in place of `diagnostics` for both commands.

| Profile | On pressing Action | Undo |
| --- | --- | --- |
| [diagnostics](templates/diagnostics.sh) | Print a snapshot of CPU policies, memory, battery and optional virtual driver readings | No setting changes |
| [touch](templates/touch.sh) | Toggle an existing explicit Show taps value for the active Android user | Restore the old value in Developer options before removing the module |
| [pulse](templates/pulse.sh) | Increment the virtual counter on a prepared lab system | Temporary count resets with the virtual device |

Each generated ZIP contains just `module.prop` and `action.sh`. No kernel loader, startup script, system overlay or network connection is included. Read [the manager instructions](references/modules.md) before installing. A ZIP hash lets you compare copies. It does not certify device compatibility.

## Build a kernel driver

The [virtual platform driver](examples/driver/irfan_pulse.c) and [Kbuild](examples/driver/Kbuild) provide a small working source project. Build a copy against the matching kernel using [the build guide](references/kernel.md). The following command is an example for a hypothetical target. Replace the release with the exact phone value from `adb shell uname -r`.

```sh
python3 scripts/driver_check.py build/irfan_pulse.ko --arch arm64 --release 5.15-example
```

The [offline checker](scripts/driver_check.py) reads uncompressed little-endian ELF64 ARM64 or x86-64 objects up to 64 MiB with a conventional section table. Exit 0 means architecture and release matched, 1 means a mismatch and 2 means input or format error. It cannot authorize loading a driver or validate the complete KMI, symbols, configuration, signature or board support.

## Verification scope

[Tests](tests/test_toolkit.py) cover packaging, ZIP changes, synthetic ARM64 ELF metadata, shell syntax, simulated settings and a virtual client. A host kernel compile is a separate check. The repository ships source only. There is no universal Android kernel binary. Physical phone and manager behavior require target-specific validation.

## Validate action output against its profile

Run `python3 scripts/profile.py examples/gaming.json --summarize examples/samples.csv` on the [synthetic measurements](examples/samples.csv). Expect one missing frequency and one temperature outside the profile. Replace the input with the action's raw CSV. Use the exact profile revision that generated the action. Check missing counts before comparing minimum, maximum and out-of-range readings. Reject duplicate, incomplete or contradictory rows. Signed current conventions vary by driver. Confirm units and charging direction before interpreting a trend. This analysis never writes to the phone.

[MIT License](LICENSE). The C example is also available under GPL-2.0-only as indicated in its SPDX header.
