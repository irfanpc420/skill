---
name: powerpoint-story-studio
description: "Build editable PowerPoint decision decks with evidence, native charts, tables, speaker notes and action owners. Use for monthly reviews and executive briefings."
---

# PowerPoint Story Studio

Identify the audience, decision and meeting length. Start from the source data and one defensible conclusion. For existing presentations, inspect the masters, aspect ratio, embedded workbooks, notes and brand conventions before editing a copy. Use this generator for new period reviews.

## Editorial and visual direction

1. State the forecast gap in the opening title. Separate forecast from observed results. Use the reporting period and scenario next to the totals. If the metric is an expense, explain whether a positive variance helps or hurts.
2. Show the trajectory with a native clustered column chart. Preserve negative values and a meaningful zero baseline. Keep the plan series visually quieter. Use a line chart for long continuous trends or a waterfall for a complete additive bridge only after changing and testing the chart code.
3. Provide exact values in native tables with at most six periods per slide. Close on one question with bounded actions, named owners and ISO dates. Put source context in speaker notes. Check that the question is answerable from the preceding evidence.
4. Preserve a supplied theme in the target project. For new work choose typography that survives the intended display, leave generous margins and reserve the strongest contrast for the decision. Avoid decorative elements that suggest data.

## Source and review contract

Use the complete sample or combine [commentary](examples/commentary.json) with `--brief brief.json` from the model skill. The commentary file contains decision, context and actions. Rewrite these fields for each new scenario. Conflicting duplicate fields stop the merge. Use two to twelve distinct labels, whole-unit forecast and plan values, and one to four actions.

Reopen the deck. Check both embedded chart series, total variance, chart description, detailed rows and notes. Render all slides at presentation size. Inspect the negative bars, labels, source lines and longest question. Long labels, translated strings and font substitution can overrun fixed boxes. Shorten or repaginate and re-render. When changing the chart manually, update the headline, tables and notes too. Deliver the editable deck, data revision and verification record.

## Run and verify

Run from this skill folder with Python 3.10+ in a virtual environment. Use a fresh output path. On Windows use `py -3` instead of `python3`.

```sh
python3 -m pip install -r requirements.txt
python3 scripts/tool.py examples/case.json --out review.pptx
python3 -B -m unittest discover -s tests -v
```

Use the [example case](examples/case.json) as the input contract. The [CLI](scripts/tool.py) accepts paths relative to the calling directory. Running the tool without an output path leaves generated files in memory. Review the [decision tests](tests/test_decision.py) and [additional checks](tests/test_tool.py) when extending the implementation.

## Local exercise

Build the sample review. Add a seventh period with forecast 5 and plan 6, then inspect the native chart and notes.

**Expected evidence** · The deck grows from four to five slides. Variance moves from -2025 to -2026. Both series contain seven values.
