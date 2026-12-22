import json
from pathlib import Path
import unittest

from scripts import tool


class WorkflowTests(unittest.TestCase):
    def setUp(self):
        self.case = json.loads(Path("examples/case.json").read_text(encoding="utf-8"))

    def test_duplicate_tap(self):
        result = tool.run(self.case)
        self.assertFalse(result["trace"][1][-1])
        self.assertEqual(result["final"], "Ready")

    def test_unreachable(self):
        self.case["states"].append("Hidden")
        self.assertEqual(tool.run(self.case)["unreachable"], ["Hidden"])

    def test_ambiguous(self):
        self.case["transitions"].append(["Idle", "Load", "Ready"])
        with self.assertRaises(ValueError):
            tool.run(self.case)
