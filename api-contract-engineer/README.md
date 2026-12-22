# API Contract Engineer

Review OpenAPI changes and implement compatible HTTP APIs. Use for evolving JSON contracts, schema diffs, status codes and consumer migrations.

[Agent workflow](SKILL.md) · [Local tool](scripts/tool.py) · [Example](examples/case.json) · [Tests](tests/test_tool.py)

## Try it

> $api-contract-engineer Compare two orders API versions, retain existing clients and add contract tests.

Use Python 3.10+ in this folder. On Windows substitute `py -3` for `python3`. The first command reads the example and prints JSON. The second runs isolated checks.

```sh
python3 scripts/tool.py examples/case.json
python3 -B -m unittest discover -s tests -v
```

Provide two OpenAPI 3 documents as `before` and `after`. The tool checks removed operations and responses, required JSON request fields, top-level input types and parameter changes. The sample introduces a required currency. References and complex schema changes require review. An empty finding list is not proof of compatibility.

## Install

Copy this entire folder to `~/.agents/skills/api-contract-engineer/` for Codex or your active Hermes profile's `skills/api-contract-engineer/`. Start a fresh session. Keep project work and generated files outside the installed skill.

[License](LICENSE)
