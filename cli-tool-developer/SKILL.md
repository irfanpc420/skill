---
name: cli-tool-developer
description: "Build streaming command-line utilities in Python. Use for JSONL processors, stable exit codes, pipes and automation."
---

# CLI Tool Developer

## Engineering workflow

1. Define command syntax and examples for stdin, file input, missing fields, Unicode, interrupted pipes and malformed records. Decide whether incomplete output is acceptable. Use stdout for machine data and stderr for diagnostics.
2. Make record transformation a pure function. Process one bounded line at a time. Treat paths and user text as data. Avoid shelling out. Add an explicit strict mode or reject stream with redacted record numbers.
3. For file replacement use a temporary file on the same filesystem, validate the complete output and ask before overwriting any existing file. Preserve file permissions deliberately.
4. Test help, empty input, a long line, invalid UTF-8, early consumer exit and a nonzero return code in a subprocess. Document packaging, version support and the pipeline's failure semantics.

## Executable check

From this folder run `python3 scripts/tool.py examples/case.json`. Adapt a private copy of the [input](examples/case.json) and check [edge cases](tests/test_tool.py).

The sample JSON selects rows by exact top-level fields. For real stdin run `python3 scripts/filter_rows.py examples/case.json < records.jsonl`. The streaming CLI caps lines at 1 MiB, emits one compact JSON object per match and exits 1 on a malformed row. Previously emitted rows remain visible. Review the selected fields before sharing output.

## Adapt a stream to the next command

Use `"rename": {"id": "orderId"}` to project selected fields into a downstream schema. Renaming happens after filtering. Both the JSON sample and the streaming command reject duplicate output names before emitting rows. Filters distinguish booleans from numbers inside arrays and objects. Test the pipeline with a malformed final line and discard partial output on a nonzero exit.

## Preserve streaming semantics

Alternate paid and pending records, then repeat a paid record at the end. Compare the output order and multiplicity with the in-memory filter. If the tool consumes line-delimited input, append one malformed final line and capture stdout, stderr and the exit status separately. Specify whether previously emitted rows remain valid for a downstream consumer.

## Project sparse records

Use `defaults` keyed by the original selected names to backfill missing fields in JSON and JSONL. Filters run against the input first. Preserve explicit null, zero and false. Leave required fields without a default so a missing value still fails. Compare renamed output keys before replacing a pipeline stage.
