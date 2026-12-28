---
name: powerpoint-layout-auditor
description: "Inspect PowerPoint slides for collisions, out-of-bounds elements, small type, missing notes and missing chart descriptions before delivery."
---

# PowerPoint Layout Auditor

Use this skill for a preflight of an existing trusted PPTX. Preserve a baseline render and the source file. Agree on the target projector or screen, brand rules and minimum type size. This scanner never saves a modified presentation.

## Inspect

1. Run `python3 scripts/tool.py examples/case.json --file review.pptx`. In file mode only min_pt comes from the case. In simulation each box contains an ID, left, top, width, height in inches and a point size.
2. Address outside findings first. Inspect the slide size and theme placeholders before adjusting coordinates. The scanner allows 0.005 inch edge rounding. It flags overlaps of more than 0.015 inches on both axes. These are triage thresholds.
3. Use the one-based slide number and s-prefixed shape ID to find the corresponding nonvisual object ID in slide XML. Check reading order, intended layering and opaque elements. For collisions, first shorten the text or split the slide. Keep deliberate overlaps documented.
4. Verify small text against the viewing distance. Inherited runs need a theme check. Review chart descriptions for actual meaning and inspect the notes list. A description that simply repeats the title may be inadequate.

## Visual acceptance

Render every slide with the expected fonts and compare before and after at the same resolution. Inspect embedded chart labels, table cell overflow, clips, transformed groups, picture crops and decorative backgrounds manually. The scanner measures top-level content rectangles and explicit run or paragraph sizes. It excludes text-free decorative shapes. Rotations, groups, inherited styles, internal chart labels and text that escapes a box require visual review.

Report confirmed defects separately from intentional overlaps. Return the slide and shape references, the corrective action and the verification render. A zero exit code means inspection completed. Read findings, inherited_runs and missing_notes before approving delivery.

## Run and verify

Run from this skill folder with Python 3.10+ in a virtual environment. Use a fresh output path. On Windows use `py -3` instead of `python3`.

```sh
python3 -m pip install -r requirements.txt
python3 scripts/tool.py examples/case.json
python3 -B -m unittest discover -s tests -v
```

Use the [example case](examples/case.json) as the input contract. The [CLI](scripts/tool.py) accepts paths relative to the calling directory. Running the tool without an output path leaves generated files in memory. Review the [decision tests](tests/test_decision.py) and [additional checks](tests/test_tool.py) when extending the implementation.

## Local exercise

Repair the sample boxes and keep the smallest type at or above 12 points.

**Expected evidence** · Identify a title and body intersection, a small body and an off-slide footer. Show an empty findings list after repair.
