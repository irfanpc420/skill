# From brief to usable takes

## Design for the edit

Identify the decision the viewer should make, the visual evidence they need and the final feeling. For a product demonstration, show the object doing its job before the beauty shot. For a tutorial, protect the pointer, control labels and time to read. For fiction, anchor space with a wide shot and preserve eyelines, light and screen direction when changing angles.

A 15-second vertical spot at 24 fps needs 360 finished frames. One example uses three shots of 84, 156 and 144 frames with two 12-frame overlaps. Keep key details outside the overlaps. Review a phone-size draft before paying for alternate takes.

| Shot | Dramatic job | Motion and transition | Reject the take if |
| --- | --- | --- | --- |
| Detail | Draw attention to the texture | Slow focus pull across a cup rim | Rim changes shape or focus never settles |
| Demonstration | Show the object in use | Locked medium shot as tea enters the cup | Fluid goes through the cup or handle switches sides |
| Resolution | Give the viewer a clean memory | Short dolly back, then hold | Branding appears in generated pixels or product leaves the crop |

## Write precise generation requests

Put invariants in project continuity. Describe each subject once with a short list of visible anchors. In each shot prompt specify framing, camera path, one physical action, lighting, materials, speed and end state. Avoid conflicting lens or exposure instructions. Keep exact copy and logos in post-production using supplied artwork. A seed is useful for controlled comparisons and cannot guarantee identity between shots.

Example continuity record

> A brushed aluminum desk lamp with one oval switch and a matte red cable. The lamp sits on the left edge of an oak desk. A north window lights the scene from screen right. Neutral daylight, soft shadows, restrained contrast. Preserve the switch position.

Example shot

> Eye-level medium close-up from the front. The lamp head rotates down through fifteen degrees around its hinge and comes to rest. The base stays still. The camera holds for the last second. Keep the right third clear for copy.

For an available reference-aware tool, provide the user's approved reference or a verified final frame from the previous shot. Check angle, shadow direction and motion at the splice. Regenerate with one change at a time. If a tool supplies only fixed-length output, request the next longer duration and trim the tail. Use handles for transitions.

## Host generation route

Run the jobs command first. Each row contains the combined prompt, requested delivery dimensions, fps, minimum source duration and target path. Adapt those fields to the actual host API. Confirm available model, cost, privacy and permitted inputs. Record returned job IDs. If a request times out, check that job before resubmitting. Save and inspect the real output. A planned request is pending until the file exists.

## Optional local LTX-Video route

Use a separate trusted environment with a compatible Diffusers release providing LTXPipeline, PyTorch with CUDA and bfloat16, transformers, accelerate, safetensors, sentencepiece, imageio and imageio-ffmpeg. Use your own licensed Diffusers-format LTX-Video checkpoint compatible with this pipeline. Check the exact model card for scheduler settings and memory limits. The adapter expects a local model directory with model_index.json. It enables CPU offload. It provides text-to-video only.

Start with a copy of [the example](../examples/spot.json) in your own project. From the skill folder, use a dry run before enabling inference.

```sh
python3 scripts/generate.py ../project/spot.json detail
python3 scripts/generate.py ../project/spot.json detail --model /models/ltx --execute --seed 42
python3 scripts/generate.py ../project/spot.json reveal --model /models/ltx --execute --seed 43
python3 scripts/tool.py render ../project/spot.json --out ../spot-review --draft
```

The dry run validates the request without importing the neural stack. Inference uses one take per call. The adapter rounds dimensions to multiples of 32, uses a frame count of 8n + 1 up to 161 frames and defaults to a 768-pixel long side. The editor scales and crops to delivery dimensions. A larger export cannot recover detail missing in a low-resolution source. For a new take, change the target filename first. Never overwrite an approved source.
