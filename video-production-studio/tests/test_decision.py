import json
from pathlib import Path
import unittest
from scripts import timeline as lab


class DecisionTests(unittest.TestCase):
    def test_middle(self):
        case = json.loads(Path("examples/case.json").read_text(encoding="utf-8"))
        r = lab.plan(case)["review"][1]
        self.assertEqual((r["solo_start"], r["solo_end_exclusive"], r["poster_frame"]), (96, 156, 125))

    def test_cue(self):
        case = json.loads(Path("examples/case.json").read_text(encoding="utf-8"))
        case["captions"] = [dict(start=78, end=96, text="A"), dict(start=96, end=100, text="B")]
        self.assertEqual(lab.plan(case)["review"][1]["caption_starts_in_transition"], [1])
