---
name: android-localization-engineer
description: "Localize Android XML resources and Compose screens. Use for translated format arguments, plural rules, missing strings, fallback and RTL layouts."
---

# Android Localization Engineer

## Implement and verify

1. Identify the active flavor, source sets, default values directory and locale qualifiers. Compare resources after the correct overlays. Preserve the fallback locale and respect translatable flags, product names and legal text.

2. Move display text to strings and plurals. Keep complete sentences in resources and use positional placeholders where translators may reorder values. In Compose, pass the count for quantity selection and again when the format string needs it.

3. Compare XML files and inspect every finding in context. Check mapped argument positions and types before correcting the translation. A locale can need different plural categories. Require other and use Android's locale behavior for actual quantities.

4. Run resource compilation and lint for the affected variant. Exercise locale switching, process recreation and large font sizes. Use pseudolocales en-XA and ar-XB on a test build to look for truncation and directional errors.

5. Verify rendered screenshots with representative native text and TalkBack. Leave translation quality decisions to a fluent reviewer. Document intentional fallback keys so future checks can distinguish them from omissions.

## Local analysis

From this skill folder, run `python3 scripts/tool.py examples/case.json` to see the [sample](examples/case.json). For project data use `python3 scripts/tool.py --files values/strings.xml values-bn/strings.xml`. Inspect the [source](scripts/tool.py) and [tests](tests/test_tool.py) when adapting the check.

Compare trusted values XML files for string and plurals entries. The sample reorders a numeric argument into a string slot. The tool compares positional arguments for common s, d, f and x conversions, ignores literal %% and flags unsupported formatting for manual review. Plural forms fall back to the base other signature for comparison. Android resource merging, ICU messages and translation quality require separate checks.

## Delivery

Respect project instructions and existing edits. For implementation requests, make the change in the project, include the regression test and rerun the relevant checks. For review requests, report evidence and locations. Record before and after results, remaining uncertainty and the rollback path. Keep private inputs and generated reports outside the installed skill.

## Reorder an indexed receipt

Change the translated receipt in a copy of the example to `%2$d %% for %1$s`. The format check should clear. Render it with a name containing RTL text and the integer 12. Confirm the percent sign appears once and the arguments are attached to the intended words. Exercise nearby plural quantities on a real locale before accepting the change.

## Audit locale-specific plural coverage

Supply `required_quantities` as a JSON array from your supported locale and Android version. For example use ["one", "few", "many", "other"] for a Polish integer review. Verify with 1, 2, 5, 12 and 22 in a localized build. Keep placeholder checks independent because category counts can differ across languages.

Run the [decision tests](tests/test_decision.py) with `python3 -B -m unittest discover -s tests -p test_decision.py -v` from this skill directory.

## Local exercise

Require the few quantity in the example resource review and preserve the supplied receipt formatting bug.

**Expected evidence** · Report both a missing quantity and a signature mismatch. Fix both without changing the argument positions used by callers.
