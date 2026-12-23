# Android Compose Developer

Build native Kotlin and Jetpack Compose screens. Use for state management, Android lifecycle restoration, accessibility and navigation.

[Agent workflow](SKILL.md) · [Local tool](scripts/tool.py) · [Example](examples/case.json) · [Tests](tests/test_tool.py)

## Try it

> $android-compose-developer Implement a retryable offline screen with a state reducer. Test rotation while loading and duplicate taps.

Use Python 3.10+ in this folder. On Windows substitute `py -3` for `python3`. The first command reads the example and prints JSON. The second runs isolated checks.

```sh
python3 scripts/tool.py examples/case.json
python3 -B -m unittest discover -s tests -v
```

Supply a named state list, initial state, transitions [source,event,destination] and a replay trace. The tool emits pure Kotlin and identifies unreachable states and ignored events. Repeated events that must trigger side effects need explicit effect handling. Integrate the reducer with the project's Kotlin package and compile in Gradle before claiming Android support.

## Turn missing transitions into regression tests

Use `uncovered_transitions[].trace` to generate one test per missing reachable edge. Each sequence starts from the initial state and takes a shortest path to the source. Assert each destination and count emitted effects separately. For the example, Load → Success → Refresh must return to Loading with exactly one new request. Verify that a late response from the earlier request cannot replace the refreshed data.

## Install

Copy this entire folder to `~/.agents/skills/android-compose-developer/` for Codex or your active Hermes profile's `skills/android-compose-developer/`. Start a fresh session. Keep project work and generated files outside the installed skill.

[License](LICENSE)
