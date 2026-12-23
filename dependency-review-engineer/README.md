# Dependency Review Engineer

Review npm lockfile changes, transitive package drift, duplicated versions and new install hooks. Use during a Node.js upgrade or dependency pull request.

[Workflow](SKILL.md) · [Tool](scripts/tool.py) · [Example](examples/case.json) · [Tests](tests/test_tool.py)

## Try this task

> $dependency-review-engineer Explain a lockfile change, identify version duplication and test the smallest upgrade.

Run locally from this folder with Python 3.10+ (Windows users can substitute `py -3`).

```sh
python3 scripts/tool.py examples/case.json
python3 -B -m unittest discover -s tests -v
```

Supply npm package-lock files using versions 2 or 3. The sample upgrades a direct dependency and leaves an older nested copy. The report compares paths, versions, origin or integrity metadata and lifecycle flags. It lists newly observed install scripts for review. Workspaces and linked packages may require separate inspection. Keep the report private because paths can contain internal package names.

For your own files, replace these paths.

```sh
python3 scripts/tool.py --files old-lock.json package-lock.json
```

## Install

Copy the complete folder to `~/.agents/skills/dependency-review-engineer/` for Codex or the active Hermes profile’s skills directory. Start a new session in your project.

[License](LICENSE)
