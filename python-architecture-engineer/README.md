# Python Architecture Engineer

Map Python dependencies and plan refactors. Use for import cycles, module boundaries, change impact and safe migrations.

[Agent workflow](SKILL.md) · [Local tool](scripts/tool.py) · [Example](examples/case.json) · [Tests](tests/test_tool.py)

## Try it

> $python-architecture-engineer Map package cycles, isolate a dependency seam and test the modules affected by a pricing change.

Use Python 3.10+ in this folder. On Windows substitute `py -3` for `python3`. The first command reads the example and prints JSON. The second runs isolated checks.

```sh
python3 scripts/tool.py examples/case.json
python3 -B -m unittest discover -s tests -v
```

Pass `modules` as dotted module names mapped to Python source strings, or run `python3 scripts/scan.py path/to/src pricing.rules` for a local source root. The scanner parses source without importing it. It includes conditional and function-local imports and cannot see dynamic imports. Confirm each reported cycle before refactoring.

## Explain why a test is affected

Follow `next_dependency` from a caller to a changed module. Each hop is a direct import and the null terminal marks a changed file. Use this shortest chain to select a boundary test in the caller and a unit test at the change. Trace dynamic imports, plugins and package initialization manually before narrowing the full suite.

## Install

Copy this entire folder to `~/.agents/skills/python-architecture-engineer/` for Codex or your active Hermes profile's `skills/python-architecture-engineer/`. Start a fresh session. Keep project work and generated files outside the installed skill.

[License](LICENSE)
