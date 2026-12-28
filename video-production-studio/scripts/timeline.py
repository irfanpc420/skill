"""Compile a strict, frame-based project into a shot list. No media I/O."""
import json
import math
import re
from pathlib import Path

TRANSITIONS = {"fade", "wipeleft", "wiperight", "slideup", "smoothleft", "fadeblack"}
SCENES = {"lagoon", "orbit", "summit"}
SIZES = {"wide": (1920, 1080), "vertical": (1080, 1920), "square": (1080, 1080)}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def fields(obj, allowed):
    require(isinstance(obj, dict), "Expected an object")
    unknown = set(obj) - set(allowed.split())
    require(not unknown, "Unknown fields " + ", ".join(sorted(unknown)))


def number(value, lo, hi, integer=False):
    require(type(value) in ((int,) if integer else (int, float))
            and math.isfinite(value) and lo <= value <= hi, f"Expected {lo} to {hi}")
    return value


def label(s, limit=120):
    require(isinstance(s, str) and s.strip() and len(s) <= limit and "\x00" not in s,
            "Check empty, invalid or overlong text")
    return s


def load(path):
    def unique(entries):
        require(len(dict(entries)) == len(entries), "Duplicate JSON key")
        return dict(entries)
    return json.loads(Path(path).read_text(encoding="utf-8-sig"), object_pairs_hook=unique)


def plan(project):
    fields(project, "size fps shots captions voice bed continuity")
    fps = number(project["fps"], 12, 60, True)
    size = project["size"]
    if isinstance(size, str):
        require(size in SIZES, "Use wide, square or vertical")
        size = list(SIZES[size])
    require(isinstance(size, list) and len(size) == 2
            and all(number(d, 144, 3840, True) % 2 == 0 for d in size), "Use even dimensions")
    shots = project["shots"]
    require(isinstance(shots, list) and 1 <= len(shots) <= 60, "Expected 1 to 60 shots")
    if "continuity" in project:
        label(project["continuity"], 2000)
    result, ids = [], set()
    total = 0
    for shot in shots:
        fields(shot, "id frames scene title kicker file prompt in speed fit focus gain transition")
        name = label(shot["id"], 48)
        require(re.fullmatch("[a-zA-Z][a-zA-Z0-9_-]*", name) and name.lower() not in ids,
                "Use unique portable shot IDs")
        ids.add(name.lower())
        length = number(shot["frames"], 2, fps * 600, True)
        overlap = 0
        if "transition" in shot:
            transition = shot["transition"]
            fields(transition, "type frames")
            require(result and transition["type"] in TRANSITIONS, "Invalid incoming transition")
            overlap = number(transition["frames"], 2, length-1, True)
            prev = result[-1]
            require(prev["frames"] > overlap + prev["overlap"], "Transitions consume previous shot")
        if "scene" in shot:
            require(shot["scene"] in SCENES, "Unknown motion scene")
            fields(shot, "id frames scene title kicker transition")
            for key in ("title", "kicker"):
                if key in shot:
                    label(shot[key], 72)
        else:
            fields(shot, "id frames file prompt in speed fit focus gain transition")
            label(shot["file"], 500)
            if "prompt" in shot:
                label(shot["prompt"], 4000)
            number(shot.get("in", 0), 0, 86400)
            number(shot.get("speed", 1), 0.5, 2)
            number(shot.get("gain", 1), 0, 4)
            require(shot.get("fit", "cover") in ("cover", "contain"), "Invalid fit")
            focus = shot.get("focus", [0.5, 0.5])
            require(isinstance(focus, list) and len(focus) == 2, "Use two crop anchors")
            for coord in focus:
                number(coord, 0, 1)
        start = total - overlap
        total = start + length
        result.append(dict(shot, start=start, end=total, overlap=overlap,
                           source_seconds=round(length * shot.get("speed", 1) / fps, 8)))
    require(total <= fps * 1800, "Split projects longer than 30 minutes into chapters")
    captions = project.get("captions", [])
    require(isinstance(captions, list), "Use a caption list")
    last = 0
    for cue in captions:
        fields(cue, "start end text")
        start = number(cue["start"], last, total-1, True)
        last = number(cue["end"], start+1, total, True)
        text = label(cue["text"], 300)
        require(not re.search(r"[{}<>\\\r]|\n\n|-->", text) and text.count("\n") <= 1,
                "Use plain captions, up to two lines")
    audio = {}
    for name in ("voice", "bed"):
        if name in project:
            track = project[name]
            fields(track, "file start gain")
            label(track["file"], 500)
            number(track.get("start", 0), 0, total-1, True)
            number(track.get("gain", 1), 0, 4)
            audio[name] = track
    review = []
    for i, shot in enumerate(result):
        outgoing = result[i+1]["overlap"] if i+1 < len(result) else 0
        first, stop = shot["start"]+shot["overlap"], shot["end"]-outgoing
        review.append(dict(id=shot["id"], solo_start=first, solo_end_exclusive=stop,
                           poster_frame=(first+stop-1)//2,
                           caption_starts_in_transition=[n for n, c in enumerate(captions, 1)
                                                         if shot["start"] <= c["start"] < first]))
    return dict(review=review, fps=fps, size=size, frames=total, seconds=total/fps,
                continuity=project.get("continuity", ""), shots=result, captions=captions, **audio)


def srt(timeline):
    def stamp(frame):
        seconds, ms = divmod(round(frame*1000/timeline["fps"]), 1000)
        minutes, s = divmod(seconds, 60)
        hours, m = divmod(minutes, 60)
        return f"{hours:02}:{m:02}:{s:02},{ms:03}"
    return "".join(f"{i}\n{stamp(c['start'])} --> {stamp(c['end'])}\n{c['text']}\n\n"
                   for i, c in enumerate(timeline["captions"], 1))


def jobs(timeline):
    rows = []
    for s in timeline["shots"]:
        if "prompt" in s:
            rows.append(dict(id=s["id"], target=s["file"],
                             prompt=(timeline["continuity"] + "\n" + s["prompt"]).strip(),
                             minimum_seconds=s.get("in", 0) + s["source_seconds"],
                             size=timeline["size"], fps=timeline["fps"]))
    return rows


def read_srt(source, fps):
    """Import plain SRT timestamps rounded to the closest output frame."""
    def frame(timestamp):
        match = re.fullmatch(r"(\d{2,}):([0-5]\d):([0-5]\d),(\d{3})", timestamp)
        require(match, "Expected HH:MM:SS,mmm")
        h, m, s, ms = map(int, match.groups())
        return round((((h*60+m)*60+s)*1000+ms)*fps/1000)

    cues = []
    for block in re.split(r"\n\s*\n", source.strip()):
        lines = block.splitlines()
        require(len(lines) >= 3 and lines[0].isdigit(), "Expected numbered SRT blocks")
        start, end = lines[1].split(" --> ")
        cues.append(dict(start=frame(start), end=frame(end), text="\n".join(lines[2:])))
    return cues
