import json
from pathlib import Path
import unittest

from scripts import tool


class WorkflowTests(unittest.TestCase):
    def setUp(self):
        self.case = json.loads(Path("examples/case.json").read_text(encoding="utf-8"))

    def test_per_loop(self):
        result = tool.run(self.case)
        self.assertEqual(result["nodes"][2]["inclusive_ms"], 30)
        self.assertEqual(result["nodes"][2]["factor"], 50)

    def test_unexecuted(self):
        self.case["plan"][0]["Plan"]["Actual Loops"] = 0
        self.assertEqual(tool.run(self.case)["nodes"][0]["estimate"], "unknown")

    def test_zero_discrepancy(self):
        self.case["plan"][0]["Plan"]["Actual Rows"] = 0
        self.assertTrue(tool.run(self.case)["nodes"][0]["zero_mismatch"])

    def test_estimates_only(self):
        doc = [{"Plan": {"Node Type": "Seq Scan", "Plan Rows": 10, "Filter": "private"}}]
        self.assertNotIn("private", str(tool.run({"plan": doc})))

    def test_bad_metric(self):
        self.case["plan"][0]["Plan"]["Actual Loops"] = -1
        with self.assertRaises(ValueError):
            tool.run(self.case)

    def test_estimate_threshold(self):
        node = self.case["plan"][0]["Plan"]
        for count, expected in ((200, True), (199, False)):
            node["Actual Rows"] = count
            self.assertEqual("0" in tool.run(self.case)["check_first"], expected)
