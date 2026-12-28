"""Local FFmpeg backend. Treat all projects and media as trusted local inputs."""
import hashlib
import json
from pathlib import Path
import subprocess
import tempfile

if __package__:
    from .timeline import require, srt
else:
    from timeline import require, srt


def run(cmd, cwd=None):
    proc = subprocess.run(cmd, cwd=cwd, capture_output=True, timeout=3600)
    if proc.returncode:
        raise ValueError(proc.stderr.decode(errors="replace")[-1800:] or "Media tool failed")
    return proc.stdout.decode(errors="replace")


def ff(*args):
    return ["ffmpeg", "-nostdin", "-hide_banner", "-loglevel", "error", "-xerror",
            "-filter_threads", "2", "-filter_complex_threads", "2", *args]


def probe(path, count=False):
    data = json.loads(run(["ffprobe", "-v", "error", "-protocol_whitelist", "file",
                           *(["-count_frames"] if count else []),
                           "-show_entries", "format=duration:stream=codec_type,codec_name,width,height,"
                           "duration,avg_frame_rate,nb_read_frames,pix_fmt,sample_rate,channels,color_transfer",
                           "-of", "json", str(path)]))
    info = {"seconds": float(data["format"].get("duration", 0))}
    for stream in data["streams"]:
        info.setdefault(stream.pop("codec_type"), stream)
    return info


def media(root, filename):
    path = (root / filename).resolve()
    require(path.is_relative_to(root) and path.is_file(), "Missing or external project asset " + filename)
    require(path.suffix.lower() in (".mp4", ".m4v", ".mov", ".mkv", ".webm", ".mp3", ".wav",
                                    ".m4a", ".flac", ".aac", ".ogg", ".png", ".jpg", ".jpeg", ".webp"),
            "Use a supported local clip, still or audio file")
    return path


def preflight(plan, root):
    files = {}
    for item in plan["shots"] + [plan[k] for k in ("bed", "voice") if k in plan]:
        if "file" not in item:
            continue
        path = media(root, item["file"])
        if path not in files:
            files[path] = probe(path)
        info = files[path]
        if "id" not in item:
            require("audio" in info, "Missing audio stream")
            if item is plan.get("voice"):
                require(info["seconds"] + item.get("start", 0)/plan["fps"] <= plan["seconds"]+.05,
                        "Voice runs past the program end")
            continue
        require("video" in info, "Missing video stream")
        v = info["video"]
        require(v.get("color_transfer") not in ("smpte2084", "arib-std-b67"),
                "Convert HDR footage to a reviewed SDR master first")
        if is_still(path):
            require(not item.get("in", 0) and item.get("speed", 1) == 1, "No retiming on stills")
        else:
            duration = float(v.get("duration", info["seconds"]))
            require(item.get("in", 0)+item["source_seconds"] <= duration+.0001,
                    "Source too short for " + item["id"])
    return files


def is_still(path):
    return path.suffix.lower() in (".png", ".jpg", ".jpeg", ".webp")


def normalize(s, size, fps, root, sources, target):
    w, h = size
    length = s["frames"]
    seconds = length/fps
    samples = round(seconds*48000)
    generate = "scene" in s
    audio = False
    if generate:
        if __package__:
            from .motion import frames
        else:
            from motion import frames
        inputs = ["-f", "rawvideo", "-pix_fmt", "rgb24", "-video_size", f"{w}x{h}",
                  "-framerate", str(fps), "-i", "pipe:0"]
    else:
        path = media(root, s["file"])
        audio = "audio" in sources[path] and s.get("gain", 1) != 0
        inputs = ["-protocol_whitelist", "file"]
        if is_still(path):
            inputs += ["-loop", "1", "-framerate", str(fps), "-t", str(seconds)]
        if "in" in s:
            inputs += ["-ss", str(s["in"])]
        inputs += ["-i", str(path)]
    if not audio:
        inputs += ["-f", "lavfi", "-i", f"anullsrc=r=48000:cl=stereo:d={seconds}"]
    rate = s.get("speed", 1)
    if s.get("fit") == "contain":
        fit = (f"scale={w}:{h}:force_original_aspect_ratio=decrease:force_divisible_by=2,"
               f"pad={w}:{h}:(ow-iw)/2:(oh-ih)/2")
    else:
        x, y = s.get("focus", [.5, .5])
        fit = (f"scale={w}:{h}:force_original_aspect_ratio=increase:force_divisible_by=2,"
               f"crop={w}:{h}:(iw-ow)*{x}:(ih-oh)*{y}")
    video = (f"settb=AVTB,setpts=(PTS-STARTPTS)/{rate},fps={fps},"
             f"tpad=stop_mode=clone:stop=2,trim=end_frame={length},{fit},setsar=1,format=yuv420p")
    tempo = f"atempo={rate}," if audio and rate != 1 else ""
    sound = (f"aresample=48000:async=1:first_pts=0,aformat=channel_layouts=stereo,{tempo}"
             f"volume={s.get('gain', 1)},apad=whole_len={samples},atrim=end_sample={samples},asetpts=N/SR/TB")
    cmd = ff(*inputs, "-map", "0:v:0", "-map", "0:a:0" if audio else "1:a",
             "-vf", video, "-af", sound,
             "-c:v", "libx264", "-preset", "veryfast", "-crf", "13", "-threads", "2",
             "-c:a", "pcm_s16le", str(target))
    if generate:
        with tempfile.TemporaryFile() as errors, subprocess.Popen(
                cmd, stdin=subprocess.PIPE, stderr=errors) as proc:
            try:
                with proc.stdin:
                    for pixels in frames(s, w, h):
                        proc.stdin.write(pixels)
            except BrokenPipeError:
                pass
            if proc.wait(timeout=300):
                errors.seek(0)
                raise ValueError(errors.read().decode(errors="replace")[-1500:])
    else:
        run(cmd)
    require(int(probe(target, True)["video"]["nb_read_frames"]) == length,
            "Normalized frame count mismatch for " + s["id"])


def compose(t, clips, root, output, burn, draft):
    fps, samples = t["fps"], round(t["seconds"]*48000)
    inputs, graph = [], []
    for i, path in enumerate(clips):
        inputs.extend(["-i", str(path)])
        graph.append(f"[{i}:v]fps={fps},settb=1/{fps}[v{i}]")
        graph.append(f"[{i}:a]asetpts=N/SR/TB[a{i}]")
    video, audio = "v0", "a0"
    for i, shot in enumerate(t["shots"][1:], 1):
        if shot["overlap"]:
            d = shot["overlap"]/fps
            offset = shot["start"]/fps
            kind = shot["transition"]["type"]
            vfilter = f"xfade=transition={kind}:duration={d}:offset={offset}"
            afilter = f"acrossfade=ns={round(d*48000)}"
        else:
            vfilter = "concat=n=2:v=1:a=0"
            afilter = "concat=n=2:v=0:a=1"
        graph.append(f"[{video}][v{i}]{vfilter},fps={fps},settb=1/{fps}[m{i}]")
        graph.append(f"[{audio}][a{i}]{afilter}[s{i}]")
        video, audio = f"m{i}", f"s{i}"
    idx = len(clips)
    for key in ("bed", "voice"):
        if key not in t:
            continue
        track = t[key]
        inputs += ["-protocol_whitelist", "file", "-i", str(media(root, track["file"]))]
        delay = round(track.get("start", 0)*48000/fps)
        gain = track.get("gain", 1)
        graph.append(f"[{idx}:a]aresample=48000,aformat=channel_layouts=stereo,asetpts=N/SR/TB,"
                     f"volume={gain},adelay={delay}S:all=1,apad=whole_len={samples},"
                     f"atrim=end_sample={samples}[{key}]")
        idx += 1
    if "bed" in t:
        graph.append(f"[{audio}][bed]amix=inputs=2:duration=first:normalize=0[under]")
        audio = "under"
    if "voice" in t:
        graph.append("[voice]asplit=2[duck][speech]")
        graph.append(f"[{audio}][duck]sidechaincompress=threshold=0.04:ratio=6:attack=15:release=310[low]")
        graph.append("[low][speech]amix=inputs=2:duration=first:normalize=0[mix]")
        audio = "mix"
    graph.append(f"[{audio}]alimiter=limit=0.89:level=false:latency=1,apad=whole_len={samples},"
                 f"atrim=end_sample={samples}[sound]")
    caption = ""
    if burn and t["captions"]:
        caption = ("subtitles=captions.srt:force_style='Fontsize=16,MarginV=24,"
                   "Outline=1.4,Shadow=0,Alignment=2',")
    graph.append(f"[{video}]{caption}format=yuv420p[picture]")
    cmd = ff(*inputs, "-filter_complex", ";".join(graph), "-map", "[picture]", "-map", "[sound]",
             "-map_metadata", "-1", "-c:v", "libx264", "-preset", "veryfast" if draft else "medium",
             "-threads", "2", "-crf", "24" if draft else "17", "-c:a", "aac", "-b:a", "192k",
             "-ar", "48000", "-movflags", "+faststart", "-r", str(fps), "-fps_mode", "cfr",
             "film.mp4")
    run(cmd, cwd=output)


def verify(path, t):
    from fractions import Fraction
    info = probe(path, True)
    v, a = info["video"], info["audio"]
    require([v["width"], v["height"]] == t["size"] and v["codec_name"] == "h264"
            and v["pix_fmt"] == "yuv420p" and Fraction(v["avg_frame_rate"]) == t["fps"],
            "Unexpected export format")
    require(int(v["nb_read_frames"]) == t["frames"], "Frame count mismatch")
    require(a["codec_name"] == "aac" and a["channels"] == 2 and a["sample_rate"] == "48000"
            and abs(float(a["duration"]) - t["seconds"]) < .05, "Unexpected audio stream or duration")
    run(ff("-i", str(path), "-map", "0:v", "-map", "0:a", "-f", "null", "-"))
    digest = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024*1024), b""):
            digest.update(block)
    return dict(media=info, sha256=digest.hexdigest(), full_decode=True)


def render(t, root, out, burn=False, draft=False):
    require(not out.exists(), "Choose a fresh output directory")
    sources = preflight(t, root)
    out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=out.parent) as temp:
        work = Path(temp)
        clips = []
        for i, shot in enumerate(t["shots"]):
            target = work / f"shot{i}.mkv"
            normalize(shot, t["size"], t["fps"], root, sources, target)
            clips.append(target)
        delivery = work / "deliver"
        delivery.mkdir()
        if t["captions"]:
            (delivery/"captions.srt").write_text(srt(t), encoding="utf-8")
        compose(t, clips, root, delivery, burn, draft)
        movie = delivery/"film.mp4"
        report = verify(movie, t)
        report.update(draft=draft, burned=bool(burn and t["captions"]))
        indexes = [(s["start"] + s["end"] - 1)//2 for s in t["shots"]]
        pick = "+".join(f"eq(n\\,{n})" for n in indexes)
        cols = min(4, len(indexes))
        rows = (len(indexes)+cols-1)//cols
        run(ff("-i", str(movie), "-vf", f"select={pick},scale=320:320:force_original_aspect_ratio=decrease,"
               f"tile={cols}x{rows}:padding=3", "-frames:v", "1", str(delivery/"review.jpg")))
        require((delivery/"review.jpg").is_file(), "Review grid missing")
        for name, data in (("timeline", t), ("qc", report)):
            (delivery/(name+".json")).write_text(json.dumps(data, indent=2), encoding="utf-8")
        # Reserve the final directory without overwriting any competing run.
        out.mkdir()
        for item in delivery.iterdir():
            item.rename(out/item.name)
    return report
