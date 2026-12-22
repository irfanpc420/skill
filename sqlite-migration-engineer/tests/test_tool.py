import json
from pathlib import Path
import unittest

from scripts import tool


class WorkflowTests(unittest.TestCase):
    def setUp(self):
        self.case = json.loads(Path("examples/case.json").read_text(encoding="utf-8"))

    def test_roundtrip(self):
        self.assertTrue(tool.run(self.case)["reapplied"])

    def test_data_loss(self):
        self.case["down"] += " DELETE FROM notes;"
        with self.assertRaisesRegex(ValueError, "Rollback"):
            tool.run(self.case)

    def test_no_attached_database(self):
        self.case["up"] = "ATTACH ':memory:' AS extra;"
        with self.assertRaises(ValueError):
            tool.run(self.case)
