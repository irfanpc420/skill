"""Plan shots, edit local media and export verified H.264 video."""
import argparse
import json
from pathlib import Path
import shutil
import subprocess

if __package__:
    from . import timeline, render
else:
    import timeline, render


def doctor():
    import importlib.util
    tools = {name: bool(shutil.which(name)) for name in ("ffmpeg", "ffprobe")}
    modules = {name: importlib.util.find_spec(name) is not None for name in ("PIL", "numpy")}
    if tools["ffmpeg"]:
        ff = render.run(["ffmpeg", "-hide_banner", "-filters"])
        enc = render.run(["ffmpeg", "-hide_banner", "-encoders"])
        tools.update({k: k in ff for k in ("xfade", "sidechaincompress", "alimiter", "subtitles")})
        tools.update({k: k in enc for k in ("libx264", "aac")})
    return {"media": tools, "motion": modules}


def inspect(path):
    import re
    info = render.probe(path)
    timeline.require("video" in info, "Expected a video")
    cmd = ["ffmpeg", "-nostdin", "-hide_banner", "-nostats", "-xerror",
           "-protocol_whitelist", "file", "-i", str(path),
           "-vf", "scdet=threshold=10,blackdetect=d=0.3:pix_th=0.10,freezedetect=n=-55dB:d=1"]
    if "audio" in info:
        cmd += ["-af", "silencedetect=n=-45dB:d=0.7,ebur128=peak=true:framelog=verbose"]
    p = subprocess.run(cmd + ["-f", "null", "-"], capture_output=True, timeout=3600)
    timeline.require(p.returncode == 0, "Analysis decode failed")
    log = p.stderr.decode(errors="replace")
    events = re.findall(r"(?:black|freeze|silence)_(?:start|end|duration):\s*[0-9.e+-]+", log)
    summary = log.rpartition("Summary:")[2]
    info["possible_cuts_seconds"] = [float(x) for x in re.findall(r"lavfi.scd.time: ([0-9.]+)", log)]
    info["review_events"] = events
    info["audio_summary"] = re.findall(r"(?:I|Peak):\s*[-.0-9inf]+ (?:LUFS|dBFS)", summary)
    return info


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    actions = parser.add_subparsers(dest="action", required=True)
    actions.add_parser("doctor")
    actions.add_parser("inspect").add_argument("file", type=Path)
    for action in ("plan", "jobs", "render", "verify", "import-srt"):
        sub = actions.add_parser(action)
        sub.add_argument("project", type=Path)
        if action == "import-srt":
            sub.add_argument("srt", type=Path)
        if action == "render":
            sub.add_argument("--out", type=Path, required=True)
            sub.add_argument("--burn", action="store_true", help="Burn in plain captions with libass")
            sub.add_argument("--draft", action="store_true", help="Faster, lower bitrate encode")
        if action == "verify":
            sub.add_argument("movie", type=Path)
    args = parser.parse_args()
    try:
        if args.action == "doctor":
            result = doctor()
        elif args.action == "inspect":
            result = inspect(args.file.resolve())
        else:
            project = timeline.load(args.project)
            t = timeline.plan(project)
            if args.action == "import-srt":
                timeline.require(not t["captions"], "Existing captions would be replaced")
                project["captions"] = timeline.read_srt(args.srt.read_text(encoding="utf-8-sig"), t["fps"])
                timeline.plan(project)
                result = project
            elif args.action == "render":
                result = render.render(t, args.project.resolve().parent, args.out.absolute(),
                                       args.burn, args.draft)
            elif args.action == "verify":
                result = render.verify(args.movie.resolve(), t)
            else:
                result = timeline.jobs(t) if args.action == "jobs" else t
        print(json.dumps(result, indent=2, ensure_ascii=True, allow_nan=False))
    except (ValueError, OSError, TypeError, KeyError, ImportError,
            OverflowError, subprocess.TimeoutExpired) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
