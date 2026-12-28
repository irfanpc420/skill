# Threshold Studio

Build a scrollable, reversible tour with saved stops, alternate paths, direct chapter links and an accessible text guide. The [five original studies](https://github.com/irfanpc420/threshold-studio) live in their own repository. A generated site has no runtime package or CDN dependencies.

[Skill](SKILL.md) · [Authoring](references/authoring.md) · [Acceptance](references/acceptance.md) · [Tests](tests/test_tool.py)

[![Vesper walkthrough](https://raw.githubusercontent.com/irfanpc420/threshold-studio/main/vesper/desktop.jpg)](https://github.com/irfanpc420/threshold-studio/tree/main/vesper)

## Install

Copy this entire directory to `~/.agents/skills/threshold-studio` for Codex, `~/.claude/skills/threshold-studio` for Claude Code or your Hermes profile's skills directory. For Muse, Cursor and other workspace agents, open the folder and ask the agent to follow SKILL.md. Host file, browser and execution support varies. Start a fresh session after installing.

## Run a local tour

Use Python 3.10+ from this folder. On Windows use `py -3` in place of `python3`. The three procedural examples need only Python's standard library. Output directories must be new.

```sh
python3 scripts/tool.py examples/case.json --out ../pavilion
python3 -m http.server 8080 --bind 127.0.0.1 --directory ../pavilion
```

Open http://127.0.0.1:8080/ and scroll, drag horizontally, use the arrows or select a stop. Open the + marker for alternate routes and bookmarks. Use Tour index for the text guide. Use A and D to turn in a panorama.

## Import a project from GitHub

Choose `vesper`, `aphelion`, `pelagia`, `meridian` or `phase`. Without --out the importer only prints the pinned link. With --out it downloads the matching brief, project and required source assets, checking each SHA-256 before making the folder available. The [film](examples/film.json) and [panorama](examples/panorama.json) layouts require these media files or your own replacements.

```sh
python3 scripts/study.py phase --out ../light-source
python3 scripts/tool.py ../light-source/project.json --out ../light-tour --max-mib 12
```

Film builds need FFmpeg with libwebp and ffprobe. Panorama builds use Pillow. The included projects are silent. Review runs and the test suite need Playwright with Chromium. Install the Python dependencies in a virtual environment.

```sh
python3 -m pip install Pillow playwright
python3 -m playwright install chromium
python3 scripts/review.py ../pavilion --out ../review
python3 -B -m unittest discover -s tests -v
```

Set SKILL_CHROMIUM for a system Chromium executable. The review folder receives one screenshot per stop per viewport and a JSON summary. Use HTTP for the site so browsers can read local panorama pixels correctly.

## Try this request

> Use $threshold-studio to turn my studio walkthrough into a four-stop site. Hold the film while visitors read about the workshops. Let them jump from the entrance to the workshop calendar, return to the entrance and download favorite stops. Use my confirmed calendar URL. Verify the route at phone width, on desktop and with reduced motion.

[MIT license](LICENSE)
