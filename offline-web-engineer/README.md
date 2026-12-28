# Offline Web Engineer

Implement service worker caching for public static assets, verify offline reloads and control version changes. Use for offline web readers, guides and PWA reliability.

> $offline-web-engineer Build a bounded offline edition of the public guide. Verify a disconnected reload and prove personalized requests stay outside its cache.

## Run the example

Use Python 3.10+ from this folder. On Windows use `py -3` in place of `python3`. The builder needs the standard library. The offline browser test additionally requires Playwright with Chromium.

```sh
python3 scripts/tool.py examples/case.json
python3 -B -m unittest discover -s tests -v
```

## Additional commands

```sh
python3 scripts/tool.py examples/case.json --out ../offline-guide
python3 -m http.server 8080 --bind 127.0.0.1 --directory ../offline-guide
```

## How to read the result

The project contains a public list of relative paths and max_bytes. Include index.html with the exact registration tag in the sample. The generator copies only eligible assets, adds registration and worker files and measures the whole output. Existing output paths are preserved.

The service worker checks fetched bytes against the build digest and rejects private or no-store responses on installation. It handles exact public URLs and maps the scope root to index.html. It does not cache arbitrary navigations, API responses or query variants. The version changes with either asset bytes or worker implementation. The browser controls activation. This is a static shell. A web manifest, app icons, install eligibility and queued writes require separate product work.

For browser tests install Playwright and Chromium, or set SKILL_CHROMIUM to a system executable. The integration test creates a disposable loopback server, waits for control, disables networking and verifies the document, stylesheet and query isolation.

## Install

Keep the folder intact. Use `~/.agents/skills/offline-web-engineer` for Codex, `~/.claude/skills/offline-web-engineer` for Claude Code or the active Hermes profile's skills directory. In other agents with file and terminal access, open this directory and ask the agent to follow SKILL.md. Run private captures in your own workspace.

[Agent instructions](SKILL.md) · [Offline reload](examples/case.json) · [Tool](scripts/tool.py) · [Tests](tests/test_tool.py) · [License](LICENSE)
