"""Optional text-to-video generation with an existing trusted local LTX-Video model."""
import argparse
import json
import math
import os
from pathlib import Path
import shutil
import tempfile

if __package__:
    from .timeline import jobs, load, plan, require
    from .render import probe
else:
    from timeline import jobs, load, plan, require
    from render import probe


def request(project, shot, root, seed, steps, max_side):
    matches = [j for j in jobs(project) if j["id"] == shot]
    require(len(matches) == 1, "Choose a shot with a prompt and a file")
    job = matches[0]
    dest = (root / job["target"]).resolve()
    require(dest.is_relative_to(root) and dest.suffix.lower() == ".mp4" and not dest.exists(),
            "Choose a new local MP4 inside the project")
    require(0 <= seed < 2**32 and 1 <= steps <= 100 and 256 <= max_side <= 1280,
            "Check seed, inference steps and maximum side")
    w, h = job["size"]
    scale = max_side / max(w, h)
    w, h = [32*round(d*scale/32) for d in (w, h)]
    require(min(w, h) >= 128, "Use a less extreme aspect ratio")
    # LTX-Video uses a temporal stride of eight and a single reference frame.
    count = math.ceil((math.ceil(job["minimum_seconds"]*job["fps"])-1)/8)*8 + 1
    require(9 <= count <= 161, "Split the generation into shots between 9 and 161 frames")
    return dict(width=w, height=h, num_frames=count, frame_rate=job["fps"],
                num_inference_steps=steps, prompt=job["prompt"]), dest


def generate(config, dest, model, seed):
    require(model.is_dir() and (model/"model_index.json").is_file(),
            "Provide a trusted local Diffusers LTX-Video model directory")
    os.environ["HF_HUB_OFFLINE"] = "1"
    import torch
    from diffusers import LTXPipeline
    from diffusers.utils import export_to_video

    require(torch.cuda.is_available() and torch.cuda.is_bf16_supported(),
            "This optional adapter requires a bfloat16-capable CUDA GPU")
    pipe = LTXPipeline.from_pretrained(str(model.resolve()), local_files_only=True,
                                      torch_dtype=torch.bfloat16, use_safetensors=True)
    pipe.enable_model_cpu_offload()
    generator = torch.Generator(device="cpu").manual_seed(seed)
    result = pipe(**config, generator=generator, output_type="pil").frames[0]
    require(len(result) == config["num_frames"], "Unexpected model frame count")
    dest.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=dest.parent) as tmp:
        candidate = Path(tmp)/"generation.mp4"
        export_to_video(result, str(candidate), fps=config["frame_rate"])
        info = probe(candidate, True)["video"]
        require(int(info["nb_read_frames"]) == config["num_frames"], "Incomplete encode")
        with candidate.open("rb") as source, dest.open("xb") as target:
            shutil.copyfileobj(source, target)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", type=Path)
    parser.add_argument("shot")
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--steps", type=int, default=40)
    parser.add_argument("--max-side", type=int, default=768)
    parser.add_argument("--model", type=Path)
    parser.add_argument("--execute", action="store_true", help="Run inference using local weights")
    args = parser.parse_args()
    try:
        t = plan(load(args.project))
        config, dest = request(t, args.shot, args.project.resolve().parent, args.seed,
                               args.steps, args.max_side)
        if args.execute:
            require(args.model is not None, "Specify --model")
            generate(config, dest, args.model, args.seed)
        print(json.dumps(dict(generated=args.execute, request=config, seed=args.seed,
                              file=str(dest)), indent=2))
    except (ValueError, OSError, KeyError, TypeError, RuntimeError, ImportError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
