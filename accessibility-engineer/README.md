# Accessibility Engineer

Implement accessible web forms, navigation and dialogs. Use for label association, keyboard flow, ARIA relationships, alternative text and screen reader testing.

[Workflow](SKILL.md) · [Tool](scripts/tool.py) · [Example](examples/case.json) · [Tests](tests/test_tool.py)

## Try this task

> $accessibility-engineer Fix the checkout form so its name, validation error and retry are usable with a keyboard.

Run locally from this folder with Python 3.10+ (Windows users can substitute `py -3`).

```sh
python3 scripts/tool.py examples/case.json
python3 -B -m unittest discover -s tests -v
```

Supply local rendered HTML as a string or file. The scanner checks duplicate IDs, missing label targets, unresolved ARIA references, missing img alt attributes and positive tabindex. It emits rule names and line numbers only. An empty alt can be correct for a decorative image. Static output cannot establish computed names, visual focus, shadow DOM behavior or WCAG conformance.

For your own files, replace these paths.

```sh
python3 scripts/tool.py --files rendered.html
```

## Install

Copy the complete folder to `~/.agents/skills/accessibility-engineer/` for Codex or the active Hermes profile’s skills directory. Start a new session in your project.

[License](LICENSE)
