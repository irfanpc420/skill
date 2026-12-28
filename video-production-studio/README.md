# Video Production Studio

A portable agent skill for directing, generating and finishing short films, product videos and social edits. Includes a local timeline renderer, three original animated scenes and an optional neural generation adapter.

[Agent instructions](SKILL.md) · [Shot direction](references/direction.md) · [Timeline format](references/timeline.md) · [Quality checks](references/finishing.md) · [Tests](tests/test_studio.py)

## Install

Copy this complete folder into a supported skills directory. For Codex use `~/.agents/skills/video-production-studio`. For Claude Code use `~/.claude/skills/video-production-studio`. For Hermes use the active profile's skills directory. In Muse or another host with file and terminal access, attach the folder or open it as a workspace and ask the agent to read SKILL.md. Each host controls its own discovery, permissions and media tools.

Use Python 3.10+, FFmpeg and ffprobe on PATH. The renderer needs libx264, AAC, xfade and sidechaincompress. Subtitle burn-in needs libass. For procedural video and full tests install Pillow and NumPy into your project's virtual environment. A bold sans-serif font is required for titles. Set STUDIO_FONT to an installed .ttf path if the default lookup fails.

From the skill folder on Linux or macOS use the following commands. On Windows PowerShell use `py -3` in place of `python3`, or `python` inside a virtual environment. Use a fresh output path for each run.

```sh
python3 -m pip install -r requirements.txt
python3 scripts/tool.py doctor
python3 scripts/tool.py plan examples/case.json
python3 scripts/tool.py render examples/case.json --out ../first-light
python3 scripts/tool.py inspect ../first-light/film.mp4
python3 scripts/tool.py verify examples/case.json ../first-light/film.mp4
python3 -B -m unittest discover -s tests -v
```

The [demo](examples/case.json) generates a silent 11.25-second title film at 1280 × 720 without credentials or downloaded model weights. The renderer retains a silent AAC stream for consistent editing. A draft uses faster encoding at the same dimensions. For faster previews make a smaller copy of the canvas in the project.

## Make your own

> Use $video-production-studio to edit the three supplied clips into a 15-second vertical launch spot. Show the product within the first second. Keep its real colors, preserve my narration and deliver a clean master plus an SRT and a captioned copy. Verify duration and show me the review grid.

1. Copy [the footage template](examples/edit.json) into an empty project folder alongside your own media. Change all filenames, frame ranges, audio settings and captions to match. The template's sample filenames refer to assets you supply.
2. For new footage, copy [the generation template](examples/spot.json) into the project. Run `python3 scripts/tool.py jobs /path/to/spot.json`. Send these requests to an authorized generator or follow the [local inference instructions](references/direction.md). Save accepted MP4s at their target paths.
3. Render the project. Add `--burn` to embed timed captions. The export folder contains film.mp4, review.jpg, timeline.json, qc.json and captions.srt when present. Keep the original project JSON for further editing. The compiled timeline is a report.
4. For existing captions, use `python3 scripts/tool.py import-srt project.json dialogue.srt` on a project without captions. Save the printed JSON as a new UTF-8 file beside the original media. On Windows use a UTF-8 capable editor or PowerShell 7.

## Scope

Plan, jobs and SRT conversion use Python's standard library. Local media editing uses FFmpeg. The optional LTX-Video adapter needs its own model environment and compatible GPU. The skill does not include pretrained weights, a hosted account, transcription or a paid service. It works with trusted local projects and does not upload footage. Use a dedicated media sandbox for unknown files.

[MIT license](LICENSE)
