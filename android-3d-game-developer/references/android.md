# Engine integration and Android delivery

## Select the existing engine branch

| Engine | Implementation | Android build |
| --- | --- | --- |
| Godot 4 | CharacterBody3D in _physics_process, SpringArm3D and Camera3D, InputMap plus screen touch indices. Use Mobile or test Compatibility for older devices. | Match export templates to engine version. Configure SDK and JDK, then create an Android preset. With a preset named Android and an existing build folder run `godot --headless --path . --export-debug Android build/game.apk`. |
| Unity URP | CharacterController or Rigidbody with one movement owner, Input System touch actions, Animator blend trees and URP quality assets. Preserve .meta files. | Install matching Android Build Support, SDK, NDK and JDK through Hub. Select Android in Build Profiles or Build Settings. Include startup scenes, set package ID and ARM64 support. Build a development APK. Use batch mode only with a verified project build method. |
| Unreal Engine 5 | CharacterMovement, Spring Arm, Enhanced Input and mobile renderer. Verify every material on the target rendering path. | Match SDK and NDK to the engine release. Configure Android package settings and default maps. Cook for a supported texture format, package Development and inspect the staged output. |

Consult the installed release's documentation for [Godot](https://docs.godotengine.org/en/stable/tutorials/export/exporting_for_android.html), [Unity](https://docs.unity3d.com/Manual/android.html) or [Unreal](https://dev.epicgames.com/documentation/en-us/unreal-engine/getting-started-with-mobile-development-in-unreal-engine). Verify current target API and store requirements before release. Keep keystores and passwords out of the repository.

## Real-device protocol

1. Confirm one authorized test device with `adb devices`. Record model, Android version, resolution, refresh rate, graphics API, quality preset and build. With user approval install a new debug package using `adb install build/game.apk` when that path matches. Preserve existing saves. Do not uninstall to resolve signing conflicts without consent.
2. Test cold launch, first interaction, interruptions, background resume, airplane mode, restart and at least ten minutes of continuous play. Include cutout and gesture navigation checks. Capture a repeatable 60-second traversal near the start and again when warm.
3. Use engine profilers and [Android performance tools](https://developer.android.com/games/optimize) to isolate main thread, render thread, GPU work, memory and frame pacing. Compare similar builds. Capture actual presentation intervals where possible. Exclude loading only if separately measured and disclosed.
4. Lower internal resolution while keeping simulation fixed. If GPU time falls, isolate transparency, fragment cost, post effects and shadow sampling individually. If CPU-bound, inspect physics, AI update rates, allocations and draw submission. For periodic stalls check shader warmup, streaming and garbage collection.
5. Compare frame percentiles, peak memory and screenshot quality on the same path. Keep quality reductions reversible. Use separate thresholds for lowering and raising quality to avoid oscillation. Verify low-tier playability and controls remain intact.

A debug APK is suitable for local tests. An AAB is a distribution bundle. Verify signing configuration, permissions, privacy declarations, version code and release-mode startup independently before distribution.
