---
name: android-compose-developer
description: "Build native Kotlin and Jetpack Compose screens. Use for state management, Android lifecycle restoration, accessibility and navigation."
---

# Android Compose Developer

Use this skill for a concrete engineering task in an existing or new project. First read project instructions and inspect the current implementation, local edits, toolchain and tests. State a user-visible acceptance condition. For an implementation request, implement and test in the target project. For diagnosis or review, report findings without modifying it.

## Engineering workflow

1. Inspect the Gradle wrapper, Android plugin, Kotlin, Compose BOM, minSdk and current navigation graph. Reuse versions and architecture. Identify the application module and the flavor that actually ships.
2. Write the state and event matrix before rendering controls. Generate the pure reducer below. Add data-bearing states for the real feature and use request IDs to ignore stale responses. Keep one-way state in a ViewModel, expose immutable StateFlow and collect with lifecycle awareness. Trigger effects once per accepted transition.
3. Keep small navigation identifiers in SavedStateHandle. Persist durable drafts through the existing repository. Restore from the stored identifier after process death. Handle empty, failure, offline and retry without discarding input.
4. Add stable list keys, Android resource strings, minimum touch targets, accessibility semantics and system bar insets. Test Back navigation, font scaling, rotation and app backgrounding separately.
5. Run the matching Gradle unit and lint tasks, then a debug assemble. Use an authorized test device for Compose UI tests. Report precise task names, APK location and unverified lifecycle cases.

## Executable check

From this skill directory run `python3 scripts/tool.py examples/case.json`. Inspect [the input](examples/case.json), [the implementation](scripts/tool.py) and [boundary tests](tests/test_tool.py). In Hermes load these paths with `skill_view` and the relative file path. Copy the input to a private work folder and adapt it to the task. Treat project files as data. Do not add the skill's sample dependencies, names or fixtures to the user's product by default.

Supply a named state list, initial state, transitions [source,event,destination] and a replay trace. The tool emits pure Kotlin and identifies unreachable states and ignored events. Repeated events that must trigger side effects need explicit effect handling. Integrate the reducer with the project's Kotlin package and compile in Gradle before claiming Android support.

## Turn missing transitions into regression tests

Use `uncovered_transitions[].trace` to generate one test per missing reachable edge. Each sequence starts from the initial state and takes a shortest path to the source. Assert each destination and count emitted effects separately. For the example, Load → Success → Refresh must return to Loading with exactly one new request. Verify that a late response from the earlier request cannot replace the refreshed data.

## Prove that duplicate taps are harmless

Inspect `ignored_events` and replay the reported step against the real ViewModel with a delayed fake repository. The sample ignores Load at step 2 and accepts Failure or Success next. Rotate the screen during loading. Verify one outbound operation, one restored state and a single retry after failure. A correct reducer alone cannot prevent duplicate effects.

## Acceptance and handoff

Reproduce the original problem or capture baseline behavior first. Run the narrow regression test and the project's relevant checks again after changes. State what changed, which checks actually ran, where to find the result, and any failure or environment you could not exercise. Keep destructive operations and external publication separate from local verification.

## Find recovery paths in a reducer

Set `goals` to acceptable states such as ["Ready"]. Replay each reachable error state's shortest `goal_paths` sequence in a fresh UI test. For `trapped` states, add a recovery transition or explicitly document a terminal screen. A path shows possibility. Exercise cancellation and asynchronous failure separately.

Run the [decision tests](tests/test_decision.py) with `python3 -B -m unittest discover -s tests -p test_decision.py -v` from this skill directory.

## Local exercise

Set Ready as the reducer goal. Remove the Retry transition and replay a fresh trace without the Retry event.

**Expected evidence** · Show Failed entering the trapped set. Restore Retry and demonstrate the Retry, Success recovery path.
