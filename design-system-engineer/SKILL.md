---
name: design-system-engineer
description: "Generate shared CSS and Compose theme tokens. Use for design system implementation, palette aliases, dark mode and contrast checks."
---

# Design System Engineer

Use this skill for a concrete engineering task in an existing or new project. First read project instructions and inspect the current implementation, local edits, toolchain and tests. State a user-visible acceptance condition. For an implementation request, implement and test in the target project. For diagnosis or review, report findings without modifying it.

## Engineering workflow

1. Inventory typography, colors, spacing, interactive states and brand constraints from representative screens. Separate raw palette values from semantic roles such as surface, on-surface and action.
2. Map light and dark roles separately. Test named foreground/background pairs at their real font sizes. Document disabled, hover, focus and error states. Keep platform units explicit and preserve existing token names during migrations.
3. Generate CSS variables and Kotlin values from reviewed inputs. Place outputs in the existing theme layer, import Compose Color and avoid direct literals in feature components. Keep a single editable token source.
4. Render a form, a dense list and an empty state at 200% text scale in both themes. Test long translations, keyboard focus, high contrast and reduced motion. Compare representative screenshots before retiring old names.

## Executable check

From this skill directory run `python3 scripts/tool.py examples/case.json`. Inspect [the input](examples/case.json), [the implementation](scripts/tool.py) and [boundary tests](tests/test_tool.py). In Hermes load these paths with `skill_view` and the relative file path. Copy the input to a private work folder and adapt it to the task. Treat project files as data. Do not add the skill's sample dependencies, names or fixtures to the user's product by default.

Use six-digit sRGB hex or @name aliases. Each pair is [foreground, background, minimum ratio]. The output includes CSS, Kotlin properties and contrast results. Only opaque flat colors are measured. Validate composited and image backgrounds on the actual screen.

## Repair a failing token pair

Read `alternatives` for existing foreground tokens that clear the unrounded threshold against the same background. Check their semantic meaning before changing a component. When no candidate qualifies, add a separate accessible token and test hover, focus, disabled and dark theme states at actual rendering sizes. Gradients and transparency require measurement after compositing.

## Verify the boundary in both renderers

Use opaque black and white in both directions with a 21 threshold. Resolve one through an alias. Compare generated Compose and CSS values and verify both pairs pass. Then capture the actual disabled state over its real surface. Composite opacity before testing that state because a token-only comparison cannot account for parent alpha.

## Acceptance and handoff

Reproduce the original problem or capture baseline behavior first. Run the narrow regression test and the project's relevant checks again after changes. State what changed, which checks actually ran, where to find the result, and any failure or environment you could not exercise. Keep destructive operations and external publication separate from local verification.

## Compare theme overrides

Use `themes` with named token overrides such as {"night":{"paper":"#101112"}}. Each theme resolves aliases from scratch and emits CSS, Compose and contrast results. Inspect `regressions` first, then existing failures. Verify the rendered states after opacity, overlays and font weight are applied.

Run the [decision tests](tests/test_decision.py) with `python3 -B -m unittest discover -s tests -p test_decision.py -v` from this skill directory.

## Local exercise

Override paper with #101112 for a night theme. Find a formerly readable foreground and repair its alias without altering the day theme.

**Expected evidence** · Identify ink on surface as a regression, verify its unrounded threshold and return the updated theme tokens for both platforms.
