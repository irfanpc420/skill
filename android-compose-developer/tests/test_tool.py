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

    def test_minimal_replay(self):
        item, = tool.run(self.case)["uncovered_transitions"]
        self.assertEqual(item["trace"], ["Load", "Success", "Refresh"])
        self.assertEqual(tool.run(dict(self.case, trace=item["trace"]))["final"], item["to"])

    def test_unreachable_edges_excluded(self):
        self.case["states"].append("Orphan")
        self.case["transitions"].append(["Orphan", "Load", "Ready"])
        self.assertNotIn("Orphan", tool.run(self.case)["shortest_traces"])

    def test_alternatives(self):
        ignored, = tool.run(self.case)["ignored_events"]
        self.assertEqual(ignored["step"], 2)
        self.assertEqual(ignored["available"], ["Failure", "Success"])
