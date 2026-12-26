import json
from pathlib import Path
import unittest

from scripts import tool


class WorkflowTests(unittest.TestCase):
    def setUp(self):
        self.case = json.loads(Path("examples/case.json").read_text(encoding="utf-8"))

    def test_improvement_hides_regression(self):
        result = tool.run(self.case)
        self.assertGreater(result["mean_delta"],0)
        self.assertEqual(result["critical_failures"], ["b"])

    def test_missing_pair(self):
        self.case["baseline"].pop("b")
        with self.assertRaises(ValueError):
            tool.run(self.case)

    def test_stable(self):
        self.case["candidate"] = self.case["baseline"]
        self.assertEqual(tool.run(self.case)["interval95"],[0,0])

    def test_regional_drop(self):
        self.case["slices"] = {"mobile": ["b", "d"]}
        row = tool.run(self.case)["slices"]["mobile"]
        self.assertLess(row["mean_delta"], 0)
        self.assertEqual(row["lowest_delta_id"], "b")

    def test_invalid_slice(self):
        for members in ([], ["a", "a"], ["absent"]):
            with self.assertRaises(ValueError):
                tool.run(dict(self.case, slices={"x": members}, min_slice_delta={}))

    def test_slice_gate(self):
        self.assertEqual(tool.run(self.case)["slice_failures"], ["mobile"])
        self.assertFalse(tool.run(dict(self.case, min_slice_delta={"mobile": -.1}))["slice_failures"])
        with self.assertRaises(ValueError):
            tool.run(dict(self.case, min_slice_delta={"typo": 0}))
