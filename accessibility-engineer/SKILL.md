---
name: accessibility-engineer
description: "Implement accessible web forms, navigation and dialogs. Use for label association, keyboard flow, ARIA relationships, alternative text and screen reader testing."
---

# Accessibility Engineer

## Implement and verify

1. Define the user journey. Reproduce it with Tab, Shift+Tab, Enter, Space and Escape as appropriate. Record the first point where focus, announcement or operation becomes unclear. Capture the rendered markup for each relevant state.

2. Run the static relationship check on each local snapshot. Fix duplicate IDs at component creation, including repeated rows. Prefer associated native labels and controls. Link instructions and errors by stable IDs and keep the accessible name consistent with the visible label.

3. Implement focus restoration on dialog close and a logical fallback when the original trigger disappears. For a failed submit focus the first invalid control or an error summary. Avoid announcing the same message twice.

4. Test the accessible name and role in a real browser. Check sequential navigation, zoom, reduced motion and contrast. Verify with a screen reader on the target platform, including dynamic status updates.

5. Keep regression assertions in the project's browser suite. For each issue provide the specific affected interaction and observed result after the change. Record remaining manual checks before making a conformance claim.

## Local analysis

From this skill folder, run `python3 scripts/tool.py examples/case.json` to see the [sample](examples/case.json). For project data use `python3 scripts/tool.py --files rendered.html`. Inspect the [source](scripts/tool.py) and [tests](tests/test_tool.py) when adapting the check.

Supply local rendered HTML as a string or file. The scanner checks duplicate IDs, missing label targets, unresolved ARIA references, missing img alt attributes and positive tabindex. It emits rule names and line numbers only. An empty alt can be correct for a decorative image. Static output cannot establish computed names, visual focus, shadow DOM behavior or WCAG conformance.

## Delivery

Respect project instructions and existing edits. For implementation requests, make the change in the project, include the regression test and rerun the relevant checks. For review requests, report evidence and locations. Record before and after results, remaining uncertainty and the rollback path. Keep private inputs and generated reports outside the installed skill.

## Trace a label that looks correct

A matching ID can still target a wrapper or a hidden input. For `non_labelable_target`, move the ID to the intended native control and update every referring element. Test two repeated rows with different values. Clicking each label must focus only its own editable field. Check custom form-associated elements in the browser.

## Audit composite widgets

Inspect ownership, flow order and active descendant references after rendering each open state. Resolve duplicate tokens, self-ownership and multiple active IDs before replaying arrow-key navigation. Verify focus announcements in a screen reader because a valid ID alone says nothing about the target role or keyboard behavior.

Run the [decision tests](tests/test_decision.py) with `python3 -B -m unittest discover -s tests -p test_decision.py -v` from this skill directory.

## Local exercise

Give a listbox id x, aria-owns "x x" and aria-activedescendant "a b". Reproduce and repair the references.

**Expected evidence** · Show self-ownership, repeated ownership, multiple active IDs and two missing targets. Verify one active option and no repeated IDs after repair.
