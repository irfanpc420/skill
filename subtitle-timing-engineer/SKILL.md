---
name: subtitle-timing-engineer
description: "Realign plain SRT subtitles using measured time anchors. Use for offset, nonuniform subtitle drift, overlaps, readability checks and WebVTT delivery."
---

# Subtitle Timing Engineer

1. Preserve the source track and confirm the exact video edit, starting timecode and subtitle language. Sample the beginning, middle and end of the program. Identify matching speech onsets or distinct visual cues in both versions.
2. Record pairs of source and target milliseconds. One anchor shifts the track uniformly. Use multiple anchors for gradual drift. When the film contains inserted scenes, deleted speech or reordered sections, split at the edit first. A continuous warp cannot restore missing dialogue.
3. Run the offline analyzer. Inspect overlaps, cues shorter than the reading rate allows and lines likely to overflow. Compare the first and last cues outside the anchors. Keep spoken words and speaker labels intact unless editing is requested.
4. Export a fresh file. Validate it in the intended player and check a phone-sized viewport with actual fonts. Inspect subtitles around each anchor, scene boundary and rapid conversation. Confirm that punctuation, shaping and line breaks remain correct.
5. Deliver the track, anchor list, exact video revision and outstanding exceptions. Recheck burned subtitles separately from selectable captions. Avoid embedding a second copy when the master already contains captions.

## Run and verify

Start from this skill directory with Python 3.10+. Run `python3 scripts/tool.py examples/case.json` and compare the output with [the operating notes](README.md). Inspect [the implementation](scripts/tool.py) and [boundary tests](tests/test_tool.py) before adapting the approach to a project. Keep private inputs outside the installed package.

Use numbered UTF-8 SRT blocks and a separate JSON list of [source_ms, target_ms] pairs. Both columns must increase strictly. Each interval uses exact rational interpolation rounded to integer milliseconds. Outside the range, the closest endpoint's offset is held constant. Negative or collapsed cues fail. The original ordering and words are preserved. WebVTT export escapes markup as plain text.

Warnings identify overlaps, more than two lines, a line above 42 code points and speed above 20 code points per second. These are review signals. Adjust editorial criteria for language and viewer needs. The analyzer does not measure glyph widths or transcribe speech.

The sample maps the first cue to 725–2195 ms. The third cue is flagged for speed. Export SRT for the Video Production Studio importer or use .vtt for a browser track. Both paths preserve existing files.

Report the user-visible outcome, the exact checks performed, the key evidence and remaining limitations. Clearly distinguish results from the fixture and results from the user's system.

## Estimate caption room

Choose `max_cps` as an integer in the JSON case. Compare `reading.extra_ms` to the next cue gap. If space runs out, revise the wording or split at a natural pause. Check the final cue against the media end. This counts Unicode code points, so review complex scripts with a fluent reader.

Run the [decision tests](tests/test_decision.py) with `python3 -B -m unittest discover -s tests -p test_decision.py -v` from this skill directory.

## Local exercise

Align the sample at 20 characters per second. Find any cue that needs more room and explain whether it can extend.

**Expected evidence** · The final cue is too fast. Quantify the deficit, distinguish the missing end boundary and verify the exported file by parsing it again.
