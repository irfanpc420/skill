# Design System Engineer

Generate shared CSS and Compose theme tokens. Use for design system implementation, palette aliases, dark mode and contrast checks.

[Agent workflow](SKILL.md) · [Local tool](scripts/tool.py) · [Example](examples/case.json) · [Tests](tests/test_tool.py)

## Try it

> $design-system-engineer Compile one brand palette for CSS and Jetpack Compose, then flag any low-contrast labels.

Use Python 3.10+ in this folder. On Windows substitute `py -3` for `python3`. The first command reads the example and prints JSON. The second runs isolated checks.

```sh
python3 scripts/tool.py examples/case.json
python3 -B -m unittest discover -s tests -v
```

Use six-digit sRGB hex or @name aliases. Each pair is [foreground, background, minimum ratio]. The output includes CSS, Kotlin properties and contrast results. Only opaque flat colors are measured. Validate composited and image backgrounds on the actual screen.

## Install

Copy this entire folder to `~/.agents/skills/design-system-engineer/` for Codex or your active Hermes profile's `skills/design-system-engineer/`. Start a fresh session. Keep project work and generated files outside the installed skill.

[License](LICENSE)
