# Android Frame Engineer

Analyze Android UI jank from saved dumpsys gfxinfo framestats. Use for missed display deadlines, frame bursts and comparisons across refresh rates.

> $android-frame-engineer Find the affected window and frame burst, correlate with a trace and verify the fix on the same scrolling journey.

## Run the example

Use Python 3.10+ from this folder. On Windows use `py -3` in place of `python3`. The tool and tests use only the standard library.

```sh
python3 scripts/tool.py examples/case.json
python3 -B -m unittest discover -s tests -v
```

## Additional commands

```sh
python3 scripts/tool.py examples/frames.txt --raw --hz 60
```

## How to read the result

For a connected authorized test device, a typical capture command is adb shell dumpsys gfxinfo com.example.app framestats > frames.txt. Substitute the actual package. Keep the complete markers and save UTF-8. The tool runs offline and does not connect to the phone. Native input accepts trailing CSV commas and multiple blocks.

Duration is FrameCompleted minus IntendedVsync in nanoseconds. The fallback is 1,000 ms divided by the selected Hz. Contiguous late rows form bursts until a good, excluded or widely separated frame. Row numbers start at one within a block. Milestones are milliseconds from intended vsync. Overrun counts do not establish how many display refreshes were actually dropped.

The sample has four valid frames, one flagged row and three late frames. Row 5 takes 10 ms and exceeds its own deadline even though a fixed 60 Hz budget would admit it. A block with no valid frames has no percentile.

## Install

Keep the folder intact. Use `~/.agents/skills/android-frame-engineer` for Codex, `~/.claude/skills/android-frame-engineer` for Claude Code or the active Hermes profile's skills directory. In other agents with file and terminal access, open this directory and ask the agent to follow SKILL.md. Run private captures in your own workspace.

[Agent instructions](SKILL.md) · [Frame deadline bursts](examples/case.json) · [Tool](scripts/tool.py) · [Tests](tests/test_tool.py) · [License](LICENSE)
