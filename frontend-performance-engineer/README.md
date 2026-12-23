# Frontend Performance Engineer

Reduce frontend asset transfer and investigate browser regressions using local HAR and sanitized journey metrics. Use for bundle budgets, page weight and cache comparisons.

[Workflow](SKILL.md) · [Tool](scripts/tool.py) · [Example](examples/case.json) · [Tests](tests/test_tool.py)

## Try this task

> $frontend-performance-engineer Find the mobile page weight regression and preserve the existing keyboard flow.

Run locally from this folder with Python 3.10+ (Windows users can substitute `py -3`).

```sh
python3 scripts/tool.py examples/case.json
python3 -B -m unittest discover -s tests -v
```

Use a HAR file or the minimal metrics emitted by the web journey tool. The sample sets explicit body-byte caps for total transfer and JavaScript. Use a JSON case with log and budgets for custom limits. A plain HAR has no assumed caps. A negative or absent bodySize is unknown. The tool avoids URLs and payloads in its output. Headers and protocol overhead are outside this measurement.

For your own files, replace these paths.

```sh
python3 scripts/tool.py --files capture.har
```

## Install

Copy the complete folder to `~/.agents/skills/frontend-performance-engineer/` for Codex or the active Hermes profile’s skills directory. Start a new session in your project.

[License](LICENSE)
