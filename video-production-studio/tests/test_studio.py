import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from scripts import generate, render, timeline, tool


def shot(name, frames=18, **opts):
    return dict(id=name, scene="lagoon", frames=frames, **opts)


def case(*shots):
    return dict(size=[256, 144], fps=24, shots=list(shots))


class Contracts(unittest.TestCase):
    def test_runtime(self):
        t = timeline.plan(timeline.load("examples/case.json"))
        self.assertEqual(t["frames"], 270)
        self.assertEqual([s["start"] for s in t["shots"]], [0, 78, 156])

    def test_jobs(self):
        t = timeline.plan(timeline.load("examples/spot.json"))
        self.assertEqual(timeline.jobs(t)[1]["minimum_seconds"], 4)
        c, _ = generate.request(t, "detail", Path.cwd(), 22, 40, 768)
        self.assertEqual(c["num_frames"], 73)
        self.assertTrue(c["prompt"].startswith(t["continuity"]))
        self.assertEqual(c["height"], 768)

    def test_existing_take(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder).resolve()
            (path/"clip.mp4").write_bytes(b"keep")
            t = timeline.plan(case(dict(id="x", frames=25, file="clip.mp4", prompt="pan")))
            with self.assertRaises(ValueError):
                generate.request(t, "x", path, 23, 20, 512)

    def test_model_limits(self):
        t = timeline.plan(case(dict(id="x", frames=200, file="clip.mp4", prompt="pan")))
        with self.assertRaises(ValueError):
            generate.request(t, "x", Path.cwd(), 12, 30, 768)

    def test_no_escape(self):
        with self.assertRaises(ValueError):
            render.media(Path.cwd(), "../README.md")

    def test_bad_transition(self):
        for kind in ("fade", "inject", "wipeleft"):
            fx = dict(type=kind, frames=10)
            for shots in ([shot("a", transition=fx)], [shot("a"), shot("b", transition=fx),
                                                      shot("c", transition=fx)]):
                with self.assertRaises(ValueError):
                    timeline.plan(case(*shots))

    def test_ids(self):
        with self.assertRaises(ValueError):
            timeline.plan(case(shot("a"), shot("A")))

    def test_schema(self):
        for change in (dict(size=[221, 240]), dict(fps=True), dict(typo="lost"),
                       dict(fps=float("nan")), dict(shots=[]), dict(shots=[shot("a", file="b")])):
            with self.assertRaises(ValueError):
                timeline.plan(dict(case(shot("a")), **change))

    def test_plain_text(self):
        for text in ("{override}", "<i>text", "a\nb\nc"):
            with self.assertRaises(ValueError):
                timeline.plan(dict(case(shot("a")), captions=[dict(start=0, end=9, text=text)]))

    def test_srt_roundtrip(self):
        cues = [dict(start=1, end=14, text="Hello\nWorld"), dict(start=14, end=18, text="Done")]
        t = timeline.plan(dict(case(shot("a")), captions=cues))
        self.assertEqual(timeline.read_srt(timeline.srt(t), 24), cues)

    def test_colliding_cues(self):
        cue = dict(start=0, end=10, text="Caption")
        with self.assertRaises(ValueError):
            timeline.plan(dict(case(shot("a")), captions=[cue, cue]))

    def test_cli_from_another_folder(self):
        with tempfile.TemporaryDirectory() as folder:
            output = subprocess.check_output([sys.executable, "-B", str(Path("scripts/tool.py").resolve()),
                                              "jobs", str(Path("examples/spot.json").resolve())], cwd=folder)
            self.assertEqual(len(json.loads(output)), 2)


class Media(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.out = self.root / "new delivery"

    def synth(self, spec, name):
        render.run(render.ff("-f", "lavfi", "-i", spec, str(self.root/name)))

    def test_three_generated_shots(self):
        tr = dict(type="fade", frames=4)
        t = timeline.plan(case(shot("one", title="TEST"), dict(shot("two", transition=tr), scene="orbit"),
                               dict(shot("three", transition=tr), scene="summit")))
        result = render.render(t, self.root, self.out)
        self.assertEqual(result["media"]["video"]["nb_read_frames"], "46")
        self.assertTrue((self.out/"review.jpg").is_file())
        self.assertIn("silence_start: 0", tool.inspect(self.out/"film.mp4")["review_events"])
        with self.assertRaises(ValueError):
            render.render(t, self.root, self.out)
        self.assertEqual(render.verify(self.out/"film.mp4", t)["sha256"], result["sha256"])

    def test_real_cuts_retime_and_mix(self):
        render.run(render.ff("-f", "lavfi", "-i", "testsrc2=size=320x180:rate=30:duration=3",
                             "-f", "lavfi", "-i", "anoisesrc=d=3:a=0.05", "-c:v", "libx264",
                             "-c:a", "aac", str(self.root/"clip one.mp4")))
        self.synth("anoisesrc=d=0.5:a=0.4", "dialogue.wav")
        self.synth("anoisesrc=d=2:a=0.1", "room.wav")
        clip = dict(file="clip one.mp4", frames=24)
        t = timeline.plan(dict(case(dict(clip, id="a", speed=1.5, **{"in": .3}),
                                    dict(clip, id="b", fit="contain", gain=0),
                                    dict(clip, id="c", speed=.5, focus=[.8,.4],
                                         transition=dict(type="wipeleft", frames=6))),
                               size=[144, 256], voice=dict(file="dialogue.wav", start=9),
                               bed=dict(file="room.wav", gain=.3),
                               captions=[dict(start=3, end=35, text="Reframed")]))
        result = render.render(t, self.root, self.out, burn=True, draft=True)
        self.assertEqual(result["media"]["video"]["nb_read_frames"], "66")
        self.assertEqual((self.out/"captions.srt").read_text(), timeline.srt(t))
        stats = tool.inspect(self.out/"film.mp4")
        self.assertTrue(stats["audio_summary"])
        self.assertNotIn("-inf", str(stats["audio_summary"]))

    def test_still_and_silent_clip(self):
        self.synth("color=red:size=160x160:rate=1:duration=1", "red.png")
        self.synth("color=white:size=160x160:rate=25:duration=1", "white.mp4")
        t = timeline.plan(case(dict(id="a", file="red.png", frames=12),
                               dict(id="b", file="white.mp4", frames=12)))
        render.render(t, self.root, self.out)
        self.assertTrue(tool.inspect(self.out/"film.mp4")["possible_cuts_seconds"])

    def test_short_input(self):
        self.synth("color=black:size=160x160:rate=24:duration=1", "short.mp4")
        t = timeline.plan(case(dict(id="a", file="short.mp4", frames=30)))
        with self.assertRaisesRegex(ValueError, "too short"):
            render.render(t, self.root, self.out)
        self.assertFalse(self.out.exists())
