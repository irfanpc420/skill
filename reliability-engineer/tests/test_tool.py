import json
from pathlib import Path
import unittest

from scripts import tool


class WorkflowTests(unittest.TestCase):
    def setUp(self):
        self.case = json.loads(Path("examples/case.json").read_text(encoding="utf-8"))

    def test_overlap(self):
        result = tool.run(self.case)
        self.assertEqual(result["total"]["bad"], 2)
        self.assertEqual(result["total"]["burn"],40)
        self.assertEqual(next(iter(result["operations"])), "save")

    def test_exact_boundary(self):
        self.case["events"] = [["get",350,200]]
        self.assertEqual(tool.run(self.case)["total"]["bad"],0)

    def test_empty(self):
        self.case["events"] = []
        with self.assertRaises(ValueError):
            tool.run(self.case)

    def test_spend_exact_budget(self):
        self.case["events"] = [["save", 1, 200]] * 99 + [["save", 1, 503]]
        row = tool.run(self.case)["total"]
        self.assertEqual(row["remaining_bad"], 0)
        self.assertTrue(row["met"])

    def test_fractional_budget(self):
        self.case["events"] = [["save", 1, 503]]
        self.assertEqual(tool.run(self.case)["total"]["remaining_bad"], -1)

    def test_exact_allowance(self):
        self.case["events"] = [["save", 350, 200]]*99 + [["save", 351, 502]]
        result = tool.run(self.case)["total"]
        self.assertEqual(result["remaining_bad"], 0)
        self.assertTrue(result["met"])
