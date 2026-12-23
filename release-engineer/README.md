# Release Engineer

Build reproducible ZIP releases from reviewed files. Use for packaging, manifest comparisons, deployment checks and rollback planning.

[Agent workflow](SKILL.md) · [Local tool](scripts/tool.py) · [Example](examples/case.json) · [Tests](tests/test_tool.py)

## Try it

> $release-engineer Package the reviewed public artifacts twice and verify byte equality and the release manifest.

Use Python 3.10+ in this folder. On Windows substitute `py -3` for `python3`. The first command reads the example and prints JSON. The second runs isolated checks.

```sh
python3 scripts/tool.py examples/case.json
python3 -B -m unittest discover -s tests -v
```

The sample creates an in-memory ZIP from UTF-8 text. For files use `python3 scripts/pack.py public-dir output.zip README.md assets/logo.svg` with explicit relative names. The packer rejects traversal, symlinks, case collisions and overwrites. It is intended for small data releases up to 64 MiB and normalizes files to mode 0644. A checksum alone does not establish publisher identity.

## Check extraction on other filesystems

The builder rejects Windows device names, trailing spaces or dots, normalized case collisions and file versus directory conflicts. If two names collapse, rename the source asset and update every import before rebuilding. Verify the final ZIP in a fresh directory on each target platform. Host path lengths and application naming rules still vary.

## Install

Copy this entire folder to `~/.agents/skills/release-engineer/` for Codex or your active Hermes profile's `skills/release-engineer/`. Start a fresh session. Keep project work and generated files outside the installed skill.

[License](LICENSE)
