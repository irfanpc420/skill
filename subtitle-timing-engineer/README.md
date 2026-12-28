# Subtitle Timing Engineer

Realign plain SRT subtitles using measured time anchors. Use for offset, nonuniform subtitle drift, overlaps, readability checks and WebVTT delivery.

> $subtitle-timing-engineer Correct subtitle timing using measured speech anchors, preserve the words and report cues that need editorial review.

## Run the example

Use Python 3.10+ from this folder. On Windows use `py -3` in place of `python3`. The tool and tests use only the standard library.

```sh
python3 scripts/tool.py examples/case.json
python3 -B -m unittest discover -s tests -v
```

## Additional commands

```sh
python3 scripts/tool.py examples/track.srt --anchors examples/anchors.json --out ../aligned.srt
```

## How to read the result

Use numbered UTF-8 SRT blocks and a separate JSON list of [source_ms, target_ms] pairs. Both columns must increase strictly. Each interval uses exact rational interpolation rounded to integer milliseconds. Outside the range, the closest endpoint's offset is held constant. Negative or collapsed cues fail. The original ordering and words are preserved. WebVTT export escapes markup as plain text.

Warnings identify overlaps, more than two lines, a line above 42 code points and speed above 20 code points per second. These are review signals. Adjust editorial criteria for language and viewer needs. The analyzer does not measure glyph widths or transcribe speech.

The sample maps the first cue to 725–2195 ms. The third cue is flagged for speed. Export SRT for the Video Production Studio importer or use .vtt for a browser track. Both paths preserve existing files.

## Install

Keep the folder intact. Use `~/.agents/skills/subtitle-timing-engineer` for Codex, `~/.claude/skills/subtitle-timing-engineer` for Claude Code or the active Hermes profile's skills directory. In other agents with file and terminal access, open this directory and ask the agent to follow SKILL.md. Run private captures in your own workspace.

[Agent instructions](SKILL.md) · [Piecewise caption sync](examples/case.json) · [Tool](scripts/tool.py) · [Tests](tests/test_tool.py) · [License](LICENSE)
