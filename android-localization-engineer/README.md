# Android Localization Engineer

Localize Android XML resources and Compose screens. Use for translated format arguments, plural rules, missing strings, fallback and RTL layouts.

[Workflow](SKILL.md) · [Tool](scripts/tool.py) · [Example](examples/case.json) · [Tests](tests/test_tool.py)

## Try this task

> $android-localization-engineer Repair the Bengali strings for the checkout screen and test plural formatting and RTL layout.

Run locally from this folder with Python 3.10+ (Windows users can substitute `py -3`).

```sh
python3 scripts/tool.py examples/case.json
python3 -B -m unittest discover -s tests -v
```

Compare trusted values XML files for string and plurals entries. The sample reorders a numeric argument into a string slot. The tool compares positional arguments for common s, d, f and x conversions, ignores literal %% and flags unsupported formatting for manual review. Plural forms fall back to the base other signature for comparison. Android resource merging, ICU messages and translation quality require separate checks.

For your own files, replace these paths.

```sh
python3 scripts/tool.py --files values/strings.xml values-bn/strings.xml
```

## Install

Copy the complete folder to `~/.agents/skills/android-localization-engineer/` for Codex or the active Hermes profile’s skills directory. Start a new session in your project.

[License](LICENSE)
