import json
from pathlib import Path
import unittest

from scripts import tool


class WorkflowTests(unittest.TestCase):
    def setUp(self):
        self.case = json.loads(Path("examples/case.json").read_text(encoding="utf-8"))

    def test_required(self):
        self.assertEqual(tool.run(self.case)["breaking"], 1)

    def test_removed_route(self):
        self.case["after"]["paths"] = {}
        self.assertEqual(tool.run(self.case)["findings"][0][2], "operation removed")

    def test_stable(self):
        self.case["after"] = self.case["before"]
        self.assertFalse(tool.run(self.case)["findings"])
