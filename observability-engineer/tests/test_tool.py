import json
from pathlib import Path
import unittest

from scripts import tool


class WorkflowTests(unittest.TestCase):
    def setUp(self):
        self.case = json.loads(Path("examples/case.json").read_text(encoding="utf-8"))

    def test_overlap(self):
        self.assertEqual(tool.run(self.case)["spans"][0]["uncovered_ms"], 10)

    def test_clip(self):
        self.case["spans"][1]["start"] = -10
        result = tool.run(self.case)
        self.assertEqual(result["clipped"], ["d"])
        self.assertEqual(result["spans"][0]["uncovered_ms"], 5)

    def test_orphan(self):
        self.case["spans"][1]["parent"] = "missing"
        self.assertEqual(tool.run(self.case)["orphans"], ["d"])

    def test_cycle(self):
        self.case["spans"][0]["parent"] = "d"
        with self.assertRaises(ValueError):
            tool.run(self.case)

    def test_duplicate(self):
        self.case["spans"].append(self.case["spans"][0])
        with self.assertRaises(ValueError):
            tool.run(self.case)

    def test_disjoint_ranges(self):
        a, b, c = self.case["spans"]
        a.update(start=0, end=100)
        b.update(start=4, end=30)
        c.update(start=60, end=110)
        self.assertEqual(tool.run(self.case)["spans"][0]["gaps_ms"], [[0, 4], [30, 60]])
