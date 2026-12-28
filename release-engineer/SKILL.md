---
name: release-engineer
description: "Build reproducible ZIP releases from reviewed files. Use for packaging, manifest comparisons, deployment checks and rollback planning."
---

# Release Engineer

## Engineering workflow

1. Confirm the version, supported runtimes, target, required files and exclusions. Record a clean source revision and dependency lock state. Review the release allowlist manually for secrets, local overrides and generated caches.
2. Rebuild from clean directories. Normalize timestamps, paths, encoding and permissions. Compare file digests and the final archive digest across builds. Inspect differences rather than stripping unknown artifacts.
3. Unpack into a disposable directory and run the consumer's real startup check. Verify platform-specific executable permissions and required resources. Keep checksums separate from any approved signing process.
4. Document deployment order, database compatibility and a known-good previous artifact. Require explicit authorization for publishing or deploying. Verify health signals and the rollback procedure on the intended environment.

## Executable check

From this folder run `python3 scripts/tool.py examples/case.json`. Adapt a private copy of the [input](examples/case.json) and check [edge cases](tests/test_tool.py).

The sample creates an in-memory ZIP from UTF-8 text. For files use `python3 scripts/pack.py public-dir output.zip README.md assets/logo.svg` with explicit relative names. The packer rejects traversal, symlinks, case collisions and overwrites. It is intended for small data releases up to 64 MiB and normalizes files to mode 0644. A checksum alone does not establish publisher identity.

## Check extraction on other filesystems

The builder rejects Windows device names, trailing spaces or dots, normalized case collisions and file versus directory conflicts. If two names collapse, rename the source asset and update every import before rebuilding. Verify the final ZIP in a fresh directory on each target platform. Host path lengths and application naming rules still vary.

## Attribute a changed archive

Add a single trailing newline to assets/theme.css in a copy of the sample. Compare the archive digest and each member digest. Only the stylesheet should differ among members. When member content is identical but archive bytes differ, compare entry order, timestamps, permissions and the compression toolchain before rebuilding.

## Review archive drift

Put a previously approved manifest under `baseline` in a JSON case. Compare `delta` before approval. Equal file hashes and a changed archive hash point to packaging drift such as ordering or metadata. A rename appears as removal and addition. Check the baseline origin independently before using it as evidence.
