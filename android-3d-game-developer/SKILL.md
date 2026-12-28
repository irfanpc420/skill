---
name: android-3d-game-developer
description: "Design, implement, profile and package original realistic 3D Android games. Use for Unity URP, Godot 4 or Unreal Engine 5 gameplay, touch controls, PBR art, animation, physics, GPU optimization, APK builds and device testing."
---

# Android 3D Game Developer

Own the playable result. For implementation requests edit the project, run available tests, inspect the rendered game and build an Android package when the toolchain permits. Keep review-only requests read-only.

## Start with executable behavior

For a new Godot project, copy [Tide Relay](starter/tide-relay/project.godot) into a separate working folder when it fits the requested loop. Keep [its physics test](starter/tide-relay/verify.gd) in sync with changes to mission rules. See [the run commands](README.md#play-tide-relay). Confirm the success marker and inspect a rendered frame. For Unity or Unreal, preserve the user's engine and reproduce the same failure, input ownership and restart checks in its native tests. Describe any engine or device checks still missing.

## Establish the target

1. Inspect project instructions, local changes, engine version, packages, renderer, scene entry point, input configuration and Android export settings. Preserve existing work. Unity uses ProjectSettings/ProjectVersion.txt, Godot uses project.godot and Unreal uses a .uproject descriptor.
2. For a new game honor the requested engine. Otherwise choose a compatible installed engine. Prefer Godot 4 Mobile for a lightweight open-source start when available. Explain the choice. Avoid engine upgrades just to implement a feature.
3. Define the player fantasy, camera, orientation, device tier and win or loss condition. For an unspecified Android target start with sustained 30 FPS and optional 60 FPS. Treat these as targets until measured. Record assumptions.
4. Use [production](references/production.md) for art, movement and interaction. Use [engine and Android delivery](references/android.md) for implementation, packaging and device checks.

## Build a complete playable slice

- Create a short loop with a controllable player, readable objective, meaningful decision, consequence and quick retry. Separate simulation, input, presentation and save state. Connect scenes and resources in the actual project. Preserve stable asset IDs.
- Start with a scale reference, a collision-tested route and a camera that can traverse it. Provide desktop test controls alongside real multi-touch. Check simultaneous movement, camera and action before adding scenery.
- Build one visually finished area with original or properly licensed assets. Record attribution and placeholders. Review a close view, gameplay view and distant silhouette. Test motion and contact at normal speed and slow motion.
- Add sound cues, controller feedback where supported, pause, resume, adjustable sensitivity, subtitles for essential speech and independent audio controls. Verify reset clears transient state and keeps intended progress.
- Add deterministic tests for win, loss, checkpoint restoration and repeated restart. Use the engine's test framework or a disposable test scene. Simulate an interrupted touch and a resumed app. Test on a real Android device when available.

## Verify and hand off

Measure frame intervals using [the budget tool](scripts/frame_budget.py) as described in [README](README.md). Compare the same scene and camera path before and after optimization. Never equate editor FPS with device throughput.

Report engine version, modified entry scene, launch steps, controls, build path, tested device and measured results. Separate implementation, compilation, device validation and any remaining visual placeholders. Never invent an APK or publish to a store without authorization.

## Locate sustained stutter

Keep frames in capture order. Open the CPU and GPU tracks at `first_frame_of_streak` (one-based, earliest tie) and inspect the next `longest_streak` frames. Compare the same route and thermal state after a single change. `excess_ms` sums positive overruns, so faster frames cannot cancel stutters. This metric cannot identify the bottleneck or count dropped display refreshes.

## Compare two device captures

Run `python3 scripts/frame_budget.py after.csv --fps 60 --baseline before.csv`. Read `delta` as candidate minus baseline. For unequal run lengths compare the over-budget fraction. Use the one-based `worst_frame` to find a spike and the longest streak for sustained load. Walk the same route with identical graphics settings and record shader warm-up separately. A positive FPS delta can coexist with a worse p99.

## Measure the worst one percent

Replay an identical camera route after warming shaders. `slowest_percent_fps` converts the mean interval of the slowest ceil(N/100) frames to FPS. Check `slow_sample_count` before comparing builds. Collect several thousand frames to reduce single-stall sensitivity and pair a negative delta with the longest streak and a profiler trace.

Run the [decision tests](tests/test_decision.py) with `python3 -B -m unittest discover -s tests -p test_decision.py -v` from this skill directory.

## Local exercise

Replay the bundled CSV at 60 FPS and replace only the 80 ms stall with 16 ms. Compare the tail and identify what still misses budget.

**Expected evidence** · Tail FPS moves from 12.5 to 25. The 18 and 40 ms frames still exceed budget. Both tail samples contain one frame.
