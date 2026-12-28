import json
from pathlib import Path
import unittest
from scripts import tool


class WorkflowTests(unittest.TestCase):
    def setUp(self):
        self.case = json.loads(Path("examples/case.json").read_text(encoding="utf-8"))

    def test_cluster(self):
        row = tool.run(self.case)["windows"][0]
        self.assertEqual(row["late"], 3)
        self.assertEqual(row["bursts"][0], dict(first=2, last=3, length=2))
        self.assertEqual(row["excluded"]["flagged"], 1)

    def test_individual_deadlines(self):
        row = tool.run(self.case)["windows"][0]
        self.assertEqual(row["bursts"][-1]["first"], 5)
        self.assertEqual(row["estimated"], 0)

    def test_fallback(self):
        self.case["dump"] = self.case["dump"].replace("FrameDeadline", "Unused")
        row = tool.run(self.case)["windows"][0]
        self.assertEqual(row["late"], 2)
        self.assertEqual(row["estimated"], 4)

    def test_multiple_windows(self):
        self.case["dump"] *= 2
        self.assertEqual(len(tool.run(self.case)["windows"]), 2)

    def test_sentinel(self):
        self.case["dump"] = self.case["dump"].replace("1043666667", str(2**63-1))
        row = tool.run(self.case)["windows"][0]
        self.assertEqual(row["excluded"]["invalid"], 1)

    def test_incomplete(self):
        with self.assertRaises(ValueError):
            tool.run({"dump": "---PROFILEDATA---\nFlags,IntendedVsync"})
