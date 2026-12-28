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

## Catch changes behind stable references

Run `python3 scripts/tool.py examples/references.json`. In the [two contracts](examples/references.json), the request body still points to Job. The candidate requires name inside Job and adds a required limit query parameter through a second reference. The old request `POST /jobs` with JSON `{}` encounters two new requirements. The [regression suite](tests/test_references.py) also keeps both references unchanged while changing both targets.

Use a private JSON object with keys `before` and `after` containing complete OpenAPI 3 documents. Convert YAML with a trusted parser first. Inspect `findings` by method and route. Exit code 2 indicates invalid or unsupported input. A comparison that runs successfully returns JSON even when it finds breaks.

| Supported comparison | Scope |
| --- | --- |
| Local JSON pointers | Resolve paths, parameters, request bodies, responses and schema positions in their own documents. Decode escaped tokens, follow chains and stop recursive edges |
| Parameter rules | Operation overrides by location and name, case-insensitive header names, new required values, narrower enums |
| Bodies and replies | JSON and +json media, nested properties and array items, narrower request enums, lost required response properties, removed statuses |
| Manual review | External documents, composition, wildcard media negotiation, read/write visibility, boolean schemas, recursive edges and authorization behavior |

The tool neither fetches remote documents nor reads referenced files. Bundle external references locally first. Reject unresolved pointers in inspected positions, unsupported 3.1 schema siblings and excessive expansion. Composition is left for manual review. Use a full validator, test old requests and decode candidate responses before signing off.

## Decide whether old callers still work

1. Put two OpenAPI 3 documents in one private JSON object with keys `before` and `after`. Run `python3 scripts/tool.py pair.json` from this folder. Read each operation and finding. Exit 0 means the comparison ran. A positive `breaking` count blocks a compatibility claim. Resolve every review item separately.
2. Follow each local `$ref` in its own version. Identical pointers can hide changed targets. Operation parameters override path parameters with the same location and name. Header names ignore case. A newly required query parameter or JSON input field can reject an old request. Check the old payload without that field.
3. Reverse the direction for outputs. Losing a required response field permits a reply that an old client may reject. Remove the field in a synthetic response and run the old decoder. Extra response fields require a strict-decoder check.
4. For a rename, accept the old spelling during migration and reject conflicting dual values. Rehearse removal with the oldest supported client. Record the operation, old request, candidate behavior, compatibility decision and migration test.

The [checker](scripts/tool.py) compares selected JSON fields, arrays, statuses and media changes. External references must be bundled first. Inspect compositions, wildcards, recursion, read/write visibility and changed authorization with a full validator and consumer tests. Zero detected breaks cannot establish compatibility. See [reference cases](tests/test_references.py).

## Install

Copy this entire folder to `~/.agents/skills/api-contract-engineer/` for Codex or your active Hermes profile's `skills/api-contract-engineer/`. Start a fresh session. Keep project work and generated files outside the installed skill.

[License](LICENSE)
