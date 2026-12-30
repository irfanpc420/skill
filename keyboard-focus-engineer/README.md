# Keyboard Focus Engineer

Analyze keyboard interaction traces for dialog focus escape, broken tab cycles, stale return targets and missing reverse navigation.

> $keyboard-focus-engineer Replay modal tab order, reverse navigation and focus restoration.

## Run offline

Use Python 3.10+ from this skill folder. On Windows replace `python3` with `py -3`. The tool reads one local JSON file and prints JSON. It uses only the standard library. Exit 2 means invalid input. A successful analysis can report problems.

```sh
python3 scripts/tool.py examples/case.json
python3 -B -m unittest discover -s tests -v
```

## Build a case

Start with the [sample](examples/case.json). Use opaque identifiers and remove private content.

Use one fixed modal. `focus_order` is the list of tabbable element IDs and `trigger` is the external opener. Each item of `focus_trace` has an `action` and the observed `focus`. Begin with open, then tab or backtab, then close. This fixture expects initial focus on the first listed element.

The report follows the ideal sequence even after divergence. It requires a full transition from every control in both directions before declaring coverage complete. A legitimate alternative initial target needs a different test plan.

Install this whole directory under the host's skills directory. Keep the [workflow](SKILL.md), scripts and examples together.
