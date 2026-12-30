# Pagination Contract Engineer

Check cursor pagination against a frozen ordered ID snapshot. Locate repeated pages, missing records and incomplete terminal conditions.

> $pagination-contract-engineer Find cursor loops, duplicate rows and missing snapshot items.

## Run offline

Use Python 3.10+ from this skill folder. On Windows replace `python3` with `py -3`. The tool reads one local JSON file and prints JSON. It uses only the standard library. Exit 2 means invalid input. A successful analysis can report problems.

```sh
python3 scripts/tool.py examples/case.json
python3 -B -m unittest discover -s tests -v
```

## Build a case

Start with the [sample](examples/case.json). Use opaque identifiers and remove private content.

Use `snapshot_ids` in expected order and a nonempty `cursor_pages` chain. Every page contains `cursor`, `next` and a list of string `ids`. The first input and last output cursors must be null. Empty nonterminal pages are allowed when their cursor advances.

An empty reference still needs a terminal page. The audit cannot reconstruct a snapshot from a mutable source. A truncated trace is reported as incomplete even when it already contains all expected IDs.

Install this whole directory under the host's skills directory. Keep the [workflow](SKILL.md), scripts and examples together.
