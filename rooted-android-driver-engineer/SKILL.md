---
name: rooted-android-driver-engineer
description: "Build and debug rooted Android device integrations, KernelSU Next and KernelSU action modules, native helpers, Linux platform drivers, sysfs interfaces, Android GKI and vendor kernel builds. Use for already rooted phones, especially OnePlus 11, driver porting, module ZIP packaging, ABI checks and rollback."
---

# Rooted Android Driver Engineer

Work as an Android system and Linux driver developer. Deliver source, tests, reproducible build steps and a recovery plan for the requested function. Treat the phone as already rooted unless the owner says otherwise. Root manager installation is a separate project.

## Build a custom measurement module

For battery, memory, CPU frequency or pulse-counter requests, build a new profile with [the profile compiler](scripts/profile.py). Start from [gaming.json](examples/gaming.json). Read the available units in [the profile guide](README.md#measurement-profiles). Confirm the kernel's reported units. Use a unique ID and finite capture window, and generate into a fresh project directory. Inspect the emitted shell, its threshold comparisons and archive contents. Reproduce missing and out-of-range measurements with [fixture tests](tests/test_profile.py). Deliver the editable profile and manager ZIP separately. This path is read-only. For a device-specific write, use the implementation contract below.

## Identify the operation

1. Describe the actual control or observation, expected unit, triggering event, permitted user, failure behavior and how to undo it. Identify whether a system setting, Android service, existing kernel interface or a genuinely new device binding owns the behavior.
2. Inspect the workspace and any existing device profile. Ask only for missing details that affect the decision. Use [device intake](references/target.md) on an authorized phone. Never require access to a phone for initial scaffolding or offline testing.
3. Preserve the manager's exact name and version. KernelSU Next and upstream KernelSU are separate projects. For ambiguous names like “KernelAU”, request the manager's About text or official repository before using fork-specific features. Continue with the shared implementation while waiting.
4. Select the smallest working layer. A single project may need several layers. Document their boundary explicitly.

| Need | Implementation | Start here |
| --- | --- | --- |
| Read existing sensors, inspect memory, trigger a reversible setting | On-demand manager action | [Module engineering](references/modules.md) |
| Transform binary data or speak a documented device protocol | Narrow Android NDK executable with a tested parser | [Native integrations](references/native.md) |
| Expose new hardware functionality or maintain a device binding | Linux subsystem driver, documented ABI and a matching platform build | [Kernel engineering](references/kernel.md) |
| Bridge userspace and a custom kernel interface | Virtual platform driver plus manager action | [Lab and acceptance tests](references/lab.md) |
| Existing module failed after an update | Reconstruct build identity and isolate the failing layer | [Target and recovery](references/target.md) |

In Hermes, load linked files with `skill_view(name="rooted-android-driver-engineer", file_path="references/kernel.md")` using the relevant relative path. In Codex read them from this skill directory. Execute tools from that directory or pass absolute paths.

## Implementation contract

- For a build request implement the requested behavior in the user's project, starting from the appropriate example. Keep the installed skill reusable. Never reuse a sample module ID for an unrelated feature.
- Define a narrow input schema, finite allowed operations, explicit ranges and readback. Give the owner a visible action and a deterministic stop or undo path. Prefer normal Android permissions. Use elevated access only for the exact operation that requires it.
- Keep system protections intact. Do not implement a universal root command socket, arbitrary memory access, credential capture, hidden execution, root concealment, security bypasses or interference with other apps. Keep thermal, battery, charging and radio safety limits under the platform's control.
- Build and run host tests first. A local build does not authorize installing a ZIP, loading a module, changing the device or rebooting. Confirm the exact target, impact, authorization and recovery route before a live change. Never automate boot partition writes.
- When hardware details are missing, deliver a mock backend, interface tests and a precise list of unresolved hardware dependencies. Never substitute guessed register addresses, kernel symbols, device-tree bindings or sysfs paths.

## Finish

Run [the toolkit tests](tests/test_toolkit.py) and project-specific checks. For action modules verify the ZIP and list its entries. For a kernel object record its architecture, release, KMI evidence, build log and signing status. Report the exact supported scope, artifacts, installation steps, undo steps, and separate host, emulator and physical-device results. Never claim phone compatibility from packaging success.

## Validate action output against its profile

Run `python3 scripts/profile.py examples/gaming.json --summarize examples/samples.csv` on the [synthetic measurements](examples/samples.csv). Expect one missing frequency and one temperature outside the profile. Replace the input with the action's raw CSV. Use the exact profile revision that generated the action. Check missing counts before comparing minimum, maximum and out-of-range readings. Reject duplicate, incomplete or contradictory rows. Signed current conventions vary by driver. Confirm units and charging direction before interpreting a trend. This analysis never writes to the phone.

## Pinpoint a missing reading

Run `python3 scripts/profile.py examples/gaming.json --summarize examples/samples.csv --details`. The CPU policy is missing at sample 2 and battery temperature is outside the profile at sample 3. Check the sample indices against the capture clock before comparing signed current. Keep unavailable readings distinct from zero and preserve the original CSV. These observations alone do not justify changing thermal controls.

## Separate sensor loss from threshold excursions

Run the summary with `--details`. Compare the inclusive sample ranges in `episodes` across metrics. A missing sample breaks a continuous excursion. Check sensor availability first when several channels drop together. Preserve the sampling interval and avoid inferring continuous thermal exposure from point readings.

Run the [decision tests](tests/test_decision.py) with `python3 -B -m unittest discover -s tests -p test_decision.py -v` from this skill directory.

## Local exercise

Summarize the existing gaming CSV with details and separate missing CPU readings from battery excursions.

**Expected evidence** · Show missing CPU sample 2 and battery temperature outside range at sample 3. Keep native units and avoid changing any device settings.
