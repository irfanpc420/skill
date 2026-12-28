---
name: python-architecture-engineer
description: "Map Python dependencies and plan refactors. Use for import cycles, module boundaries, change impact and safe migrations."
---

# Python Architecture Engineer

## Engineering workflow

1. Read package entry points, configuration and public imports. Keep a baseline of behavior with a characterization test before changing structure. Draw the graph in the direction importer → dependency.
2. Inspect cycles reported below and verify whether imports are runtime, local, optional or type-only. Check dynamic plugin discovery separately. Identify the smallest stable interface at a domain boundary. Avoid a broad shared utility layer.
3. Move one dependency at a time. Keep a temporary public import path if consumers need migration. Move side effects to explicit construction, inject adapters and test the replacement with the old behavior suite.
4. Use the reverse closure for test selection. Re-run a clean process import and application entry point. Remove compatibility shims only after callers have moved. Compare the graph and test outcomes after each change.

## Executable check

From this folder run `python3 scripts/tool.py examples/case.json`. Adapt a private copy of the [input](examples/case.json) and check [edge cases](tests/test_tool.py).

Pass `modules` as dotted module names mapped to Python source strings, or run `python3 scripts/scan.py path/to/src pricing.rules` for a local source root. The scanner parses source without importing it. It includes conditional and function-local imports and cannot see dynamic imports. Confirm each reported cycle before refactoring.

## Explain why a test is affected

Follow `next_dependency` from a caller to a changed module. Each hop is a direct import and the null terminal marks a changed file. Use this shortest chain to select a boundary test in the caller and a unit test at the change. Trace dynamic imports, plugins and package initialization manually before narrowing the full suite.

## Verify a cycle removal

Remove the import from pricing.rules to billing.totals in a copy of the example. Recompute the graph. The cycle disappears while billing and UI still depend on pricing. Test all three modules in a fresh interpreter and include an import-order test for any public re-exports. Check plugin discovery separately for dynamic imports.

## Enforce module boundaries

Declare `forbidden_imports` as ordered module pairs in a JSON case, for example [["ui", "pricing.rules"]]. Each violation gives a shortest static import chain. Break one edge at an interface and rerun to expose alternate routes. Validate dynamic imports separately by exercising the entry point.
