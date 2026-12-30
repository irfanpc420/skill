---
name: artifact-reproducibility-engineer
description: "Check reproducible builds using file manifests. Separate path changes, content differences, file mode changes and timestamp-only drift."
---

# Artifact Reproducibility Engineer

Build the same revision twice with isolated workspaces and pinned dependencies. Export file lists before archiving. Compare paths, content identifiers and executable bits before normalizing timestamps.

Trace differing bytes to nondeterministic inputs such as generated IDs or locale. Treat a mode change as significant. Even when manifests agree, compare final archive bytes independently before claiming a reproducible release.

From the installed folder run `python3 scripts/tool.py examples/case.json` to learn the format. Substitute a sanitized local case and compare the relevant output fields. [Input contract and limits](README.md).
