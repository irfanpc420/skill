# Responsive Layout Engineer

Audit exported DOM rectangles at multiple widths for viewport overflow, missing primary controls, insufficient hit area and unintended overlap.

> $responsive-layout-engineer Locate horizontal clipping and overlapping controls by viewport.

## Run offline

Use Python 3.10+ from this skill folder. On Windows replace `python3` with `py -3`. The tool reads one local JSON file and prints JSON. It uses only the standard library. Exit 2 means invalid input. A successful analysis can report problems.

```sh
python3 scripts/tool.py examples/case.json
python3 -B -m unittest discover -s tests -v
```

## Build a case

Start with the [sample](examples/case.json). Use opaque identifiers and remove private content.

Use `layout_samples` with integer `width` and `boxes` containing `id`, `x`, `y`, `w`, `h`. Round fractional bounds outward consistently. Provide `required_controls` and the project-specific `min_target`. Negative origins are allowed for detection. Boxes touching at edges do not overlap.

At most 250 controls per sample. The check permits vertical scrolling and measures rectangular intersections without assuming paint order. A design threshold is not a universal accessibility ruling.

Install this whole directory under the host's skills directory. Keep the [workflow](SKILL.md), scripts and examples together.
