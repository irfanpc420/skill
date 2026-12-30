# Artifact Reproducibility Engineer

Check reproducible builds using file manifests. Separate path changes, content differences, file mode changes and timestamp-only drift.

> $artifact-reproducibility-engineer Compare two build manifests and isolate packaging drift.

## Run offline

Use Python 3.10+ from this skill folder. On Windows replace `python3` with `py -3`. The tool reads one local JSON file and prints JSON. It uses only the standard library. Exit 2 means invalid input. A successful analysis can report problems.

```sh
python3 scripts/tool.py examples/case.json
python3 -B -m unittest discover -s tests -v
```

## Build a case

Start with the [sample](examples/case.json). Use opaque identifiers and remove private content.

Use `build_a` and `build_b` arrays from trusted inventories. Each row contains a unique relative POSIX `path`, `digest` from the same external tool, integer `bytes`, four-digit octal permission `mode` and integer `mtime`. A digest is an opaque label supplied by the caller.

This comparison does not read build files or validate signatures. The report distinguishes runtime differences from timestamp-only differences. Record packaging order, ownership and compression options separately.

Install this whole directory under the host's skills directory. Keep the [workflow](SKILL.md), scripts and examples together.
