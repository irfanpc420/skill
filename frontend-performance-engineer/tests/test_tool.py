import json
from pathlib import Path
import unittest

from scripts import tool


class WorkflowTests(unittest.TestCase):
    def setUp(self):
        self.case = json.loads(Path("examples/case.json").read_text(encoding="utf-8"))

    def test_budget(self):
        self.assertEqual(tool.run(self.case)["budgets"], {"total": "incomplete", "script": "over"})

    def test_unknown_over_limit(self):
        self.case["budgets"]["total"] = 1
        self.assertEqual(tool.run(self.case)["budgets"]["total"], "over")

    def test_no_private_fields(self):
        self.case["log"]["entries"][0]["request"] = {"url": "private"}
        self.assertNotIn("private", str(tool.run(self.case)))

    def test_boundary(self):
        self.case["budgets"]["script"] = 98000
        self.assertEqual(tool.run(self.case)["budgets"]["script"], "within")

    def test_invalid(self):
        self.case["log"]["entries"][0]["response"]["bodySize"] = -2
        with self.assertRaises(ValueError):
            tool.run(self.case)

    def test_largest_known(self):
        result = tool.run(self.case)["largest_known"]
        self.assertEqual(result[0]["bytes"], 98000)
        self.assertEqual(result[0]["category"], "script")
        self.assertTrue(all(r["bytes"] >= 0 for r in result))
