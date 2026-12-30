# Flaky Test Analyst

Diagnose inconsistent CI tests from repeated attempts at a fixed commit and environment. Expose failures masked by retries.

> $flaky-test-analyst Separate first-run failures, retry masking and outcome flips.

## Run offline

Use Python 3.10+ from this skill folder. On Windows replace `python3` with `py -3`. The tool reads one local JSON file and prints JSON. It uses only the standard library. Exit 2 means invalid input. A successful analysis can report problems.

```sh
python3 scripts/tool.py examples/case.json
python3 -B -m unittest discover -s tests -v
```

## Build a case

Start with the [sample](examples/case.json). Use opaque identifiers and remove private content.

Use one revision and environment per file. `test_attempts` rows contain `test`, `run`, one-based `attempt` and boolean `passed`. Use a fresh run ID for each independent invocation. Missing attempts invalidate a sequence.

The tool counts adjacent attempt flips, first-run failures, final failures and masked failures. An all-green or all-red sample cannot rule out intermittent behavior. Include failed jobs in the export.

Install this whole directory under the host's skills directory. Keep the [workflow](SKILL.md), scripts and examples together.
