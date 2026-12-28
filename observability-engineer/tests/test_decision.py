import json
from pathlib import Path
import unittest
from scripts import tool as lab


class DecisionTests(unittest.TestCase):
    def test_overlap(self):
        case = json.loads(Path("examples/case.json").read_text(encoding="utf-8"))
        r = lab.run(case)["spans"][0]
        self.assertEqual((r["parallel_ms"], r["peak_children"]), (30, 2))

    def test_touch(self):
        case = json.loads(Path("examples/case.json").read_text(encoding="utf-8"))
        case["spans"][-1]["start"] = 75
        self.assertEqual(lab.run(case)["spans"][0]["peak_children"], 1)
