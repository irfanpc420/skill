# Android 3D Game Developer

A Codex skill for building original Android games with realistic materials, lighting, character motion, touch controls and measured frame pacing.

[Instructions](SKILL.md) · [Game production](references/production.md) · [Engine setup and testing](references/android.md)

## Ubuntu and VS Code

Extract the [hub archive](https://github.com/irfanpc420/skill/archive/refs/heads/main.zip). Copy the entire `android-3d-game-developer` directory to `~/.agents/skills/` for personal use or `.agents/skills/` in your game project for project use. Restart Codex if discovery needs refreshing. Open the project in VS Code, then enter this in Codex.

> $android-3d-game-developer Build an original third-person mountain rescue game for my OnePlus 11. Inspect the installed engine first. Implement the playable Ridge Rescue slice, multi-touch controls and a restartable mission. Target stable 60 FPS with a 30 FPS fallback. Build a debug APK if possible and report what you actually tested.

## Frame analysis

From this skill folder run the example using Python 3.9 or later. No extra packages are needed.

```sh
python3 scripts/frame_budget.py examples/frames.csv --fps 30
python3 -m unittest discover -s tests -v
```

The five synthetic intervals average 29.41 FPS, but two exceed the 33.33 ms budget. One exceeds twice the budget. Replace the CSV with one positive interval per row under `frame_ms`. Use consecutive presentation timestamps converted to milliseconds and differenced first. The tool uses nearest-rank percentiles and strict budget comparisons. Record timestamp precision. Short samples cannot establish sustained performance.

The skill supplies workflows and tools. Install the selected engine and its Android toolchain separately for actual builds.
