import json
from pathlib import Path
import unittest
from scripts import tool


class WorkflowTests(unittest.TestCase):
    def setUp(self):
        self.case = json.loads(Path("examples/case.json").read_text(encoding="utf-8"))

    def test_piecewise(self):
        cues, result = tool.align(self.case)
        self.assertEqual(cues[0][:2], (725, 2195))
        self.assertEqual(cues[1][0], 2300)
        self.assertEqual(result["findings"], [{"cue": 3, "issue": "fast"}])

    def test_offset_outside_span(self):
        cues, _ = tool.align(dict(self.case, anchors_ms=[[1000, 1150], [3000, 3450]]))
        self.assertEqual(cues[0][0], 650)
        self.assertEqual(cues[-1][1], 5000)

    def test_negative_start(self):
        with self.assertRaises(ValueError):
            tool.align(dict(self.case, anchors_ms=[[1000, 0]]))

    def test_nonmonotonic(self):
        with self.assertRaises(ValueError):
            tool.align(dict(self.case, anchors_ms=[[0, 200], [1000, 150]]))

    def test_webvtt(self):
        raw = tool.encode([(0, 900, "A & B < C")], True)
        self.assertTrue(raw.startswith("WEBVTT"))
        self.assertIn("00:00:00.900", raw)
        self.assertIn("A &amp; B &lt; C", raw)

    def test_nested_overlaps(self):
        text = self.case["srt"].replace("00:00:01,900", "00:00:06,000")
        result = tool.run(dict(self.case, srt=text))
        self.assertEqual([r["cue"] for r in result["findings"] if r["issue"] == "overlap"], [2,3])

    def test_srt_roundtrip(self):
        cues, _ = tool.align(self.case)
        self.assertEqual(tool.align({"srt": tool.encode(cues, False)})[0], cues)
