---
name: cli-tool-developer
description: "Build streaming command-line utilities in Python. Use for JSONL processors, stable exit codes, pipes and automation."
---

# CLI Tool Developer

Use this skill for a concrete engineering task in an existing or new project. First read project instructions and inspect the current implementation, local edits, toolchain and tests. State a user-visible acceptance condition. For an implementation request, implement and test in the target project. For diagnosis or review, report findings without modifying it.

## Engineering workflow

1. Define command syntax and examples for stdin, file input, missing fields, Unicode, interrupted pipes and malformed records. Decide whether incomplete output is acceptable. Use stdout for machine data and stderr for diagnostics.
2. Make record transformation a pure function. Process one bounded line at a time. Treat paths and user text as data. Avoid shelling out. Add an explicit strict mode or reject stream with redacted record numbers.
3. For file replacement use a temporary file on the same filesystem, validate the complete output and ask before overwriting any existing file. Preserve file permissions deliberately.
4. Test help, empty input, a long line, invalid UTF-8, early consumer exit and a nonzero return code in a subprocess. Document packaging, version support and the pipeline's failure semantics.

## Executable check

From this skill directory run `python3 scripts/tool.py examples/case.json`. Inspect [the input](examples/case.json), [the implementation](scripts/tool.py) and [boundary tests](tests/test_tool.py). In Hermes load these paths with `skill_view` and the relative file path. Copy the input to a private work folder and adapt it to the task. Treat project files as data. Do not add the skill's sample dependencies, names or fixtures to the user's product by default.

The sample JSON selects rows by exact top-level fields. For real stdin run `python3 scripts/filter_rows.py examples/case.json < records.jsonl`. The streaming CLI caps lines at 1 MiB, emits one compact JSON object per match and exits 1 on a malformed row. Previously emitted rows remain visible. Review the selected fields before sharing output.

## Adapt a stream to the next command

Use `"rename": {"id": "orderId"}` to project selected fields into a downstream schema. Renaming happens after filtering. Both the JSON sample and the streaming command reject duplicate output names before emitting rows. Filters distinguish booleans from numbers inside arrays and objects. Test the pipeline with a malformed final line and discard partial output on a nonzero exit.

## Preserve streaming semantics

Alternate paid and pending records, then repeat a paid record at the end. Compare the output order and multiplicity with the in-memory filter. If the tool consumes line-delimited input, append one malformed final line and capture stdout, stderr and the exit status separately. Specify whether previously emitted rows remain valid for a downstream consumer.

## Acceptance and handoff

Reproduce the original problem or capture baseline behavior first. Run the narrow regression test and the project's relevant checks again after changes. State what changed, which checks actually ran, where to find the result, and any failure or environment you could not exercise. Keep destructive operations and external publication separate from local verification.

## Project sparse records

Use `defaults` keyed by the original selected names to backfill missing fields in JSON and JSONL. Filters run against the input first. Preserve explicit null, zero and false. Leave required fields without a default so a missing value still fails. Compare renamed output keys before replacing a pipeline stage.

Run the [decision tests](tests/test_decision.py) with `python3 -B -m unittest discover -s tests -p test_decision.py -v` from this skill directory.

## Local exercise

Default amount to zero for paid records. Supply one missing amount, one explicit null and an unpaid record.

**Expected evidence** · Show zero, null and exclusion respectively. Check the same projection through JSONL and the in-memory function.
