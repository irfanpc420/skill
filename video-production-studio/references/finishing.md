# Review and handoff

## Technical checks

Run the verify command against the exact delivered file and input project. The renderer counts frames, checks dimensions, constant-rate target metadata, pixel format, H.264, stereo AAC, 48 kHz and audio duration. It decodes the export and records a SHA-256 digest. A valid file can still contain the wrong scene.

Run inspect on the exported movie. Treat detected cuts, black sections, frozen frames and silence as review markers. Scene detection can mistake flashes for cuts. Motionless title cards and intentional pauses may be correct. The analysis reports FFmpeg EBU R128 integrated loudness and peak readings where supported. Match the delivery specification. For a typical online speech mix, begin near −16 LUFS integrated and keep true peaks below −1 dBTP unless a platform requests otherwise. The limiter alone does not target integrated loudness.

## Editorial checks

1. Look at the review grid to catch wrong sources, broken crops and style drift. It contains one midpoint per shot. Review the complete video at playback speed before claiming a visual pass.
2. Step through the frame before, at and after every cut. For dissolves inspect both overlap edges and the midpoint. Reject ghosted faces, abrupt motion direction changes and accidental one-frame flashes.
3. Review captions with sound off. Keep names and numbers exact. Check punctuation, timing, descenders, glyph shaping and line breaks. On vertical deliverables account for platform controls and captions covering the bottom.
4. Listen to the master without looking. Check edits around breaths, clicks at cuts, phase cancellation in mono, audible pumping and late or repeated dialogue. Verify lip sync near the beginning and end. Check the original clip if offset grows over time.
5. Compare the first and last frames with the intended opening and closing states. Review the final file at phone size. Verify the upload or platform transcode separately only when authorized.

## Recover without losing an accepted version

| Symptom | Next action |
| --- | --- |
| Rate or duration mismatch | Inspect decoded timestamps, VFR behavior and the actual source length. Conform a copy and retry |
| Caption boxes or missing letters | Install a suitable font, recheck libass support and render a short excerpt |
| Dialogue doubles | Mute the repeated clip track, then align the external voice |
| A generator changes the object | Reuse an accepted reference through a compatible backend or reduce shot complexity |
| GPU memory exhausted | Lower the requested generation dimensions or divide the take at a natural cut |
| QA tool is unavailable | Hand off the technical evidence that exists and name the outstanding check |

Deliver the source project and relative asset manifest separately from the public file. Include licenses where required. Keep each revision in a new output directory. Avoid distributing private takes or model weights.
