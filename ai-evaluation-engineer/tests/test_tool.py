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
