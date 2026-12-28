# Project contract

Project input is UTF-8 JSON. The examples cover [generated motion](../examples/case.json), [local footage](../examples/edit.json) and [model requests](../examples/spot.json). Relative media paths resolve from the project file. Keep all media under that directory. Use forward slashes in JSON paths on all platforms. Unknown keys and duplicate object keys fail validation.

## Timing

- Use integer fps from 12 through 60 and even canvas dimensions from 144 through 3840. Named sizes are wide (1920 × 1080), vertical (1080 × 1920) and square (1080 × 1080).
- Use 1 to 60 shots. Each shot lasts 2 frames to 10 minutes. Split programs over 30 minutes into chapters. Start at frame zero. End frames are exclusive.
- The first shot starts at zero. Each subsequent shot starts at the previous end minus its incoming transition length. Two overlaps must leave at least one unblended frame in the middle shot. A cut has zero overlap.
- Source in points are in seconds. Shot duration, transition length, caption timing and audio offsets are in output frames. A 90-frame shot at 30 fps and speed 1.5 needs 4.5 seconds of source after the in point.
- NTSC fractional frame rates, variable-rate masters and frame interpolation require a separate conform workflow. The editor normalizes source cadence to the chosen integer frame rate.

## Shot fields

| Field | Meaning |
| --- | --- |
| id, frames | Unique portable name starting with a letter and output frame count |
| scene | One of orbit, summit or lagoon. Use title and kicker for optional centered text |
| file | Local MP4, M4V, MOV, MKV, WebM, PNG, JPEG or WebP source instead of scene |
| prompt | Optional text-to-video instruction for a missing file. Global continuity is prepended |
| in, speed | Source offset defaults to 0 seconds. Playback speed is 0.5 to 2. Stills use neither |
| fit | cover crops to fill. contain uses black padding to preserve the full image |
| focus | Two values between 0 and 1 positioning the crop in the available overflow. 0.5 centers, 1 aligns right or bottom |
| gain | Linear source audio level from 0 to 4. Use 0 to mute. Absent audio becomes silence |
| transition | Incoming object with type and frames. Allowed types are fade, fadeblack, wipeleft, wiperight, slideup and smoothleft |

## Audio and captions

Optional voice and bed objects accept file, start and gain. Use WAV, MP3, FLAC, M4A, AAC, OGG or the first audio stream of a supported clip. Audio starts at frame zero unless offset. Bed audio trims or pads without looping. The voice must fit within the program. Speech ducks the combination of source and bed. During visual overlaps the original clip audio crossfades. A limiter controls peaks. Check the encoded result for true peaks and speech clarity.

Captions are ordered non-overlapping objects with start, end and text. Use up to two plain lines per cue. Rich markup, braces and backslash commands are unsupported. Subtitle import rounds SRT milliseconds to the nearest frame. Check the displayed text at the target size. For Bengali use an installed font with Bengali glyphs and verify shaping, line breaks and compound characters in rendered frames. The built-in title tracking is intended for short Latin titles. Prefer a prepared graphic for complex typography.

## Resource envelope

The renderer normalizes clips to temporary H.264 and PCM intermediates before combining them. Leave disk space for all intermediates plus the export. Keep the project path stable during rendering. Preflight rejects tagged PQ and HLG inputs. Normalize HDR and non-square pixel material separately with a reviewed color workflow. The output is an 8-bit H.264 delivery file. Preserve the source for future grading.
