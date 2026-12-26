import json
from pathlib import Path
import unittest

from scripts import tool


class WorkflowTests(unittest.TestCase):
    def setUp(self):
        self.case = json.loads(Path("examples/case.json").read_text(encoding="utf-8"))

    def test_type_drift(self):
        self.assertEqual(tool.run(self.case)["issues"], [["receipt", "arguments", "text"]])

    def test_reordered(self):
        self.case["translated"] = self.case["translated"].replace("%2$s", "%2$d")
        self.assertFalse(tool.run(self.case)["issues"])

    def test_plural(self):
        self.case["translated"] = self.case["translated"].replace("other", "few")
        self.assertIn(["items", "missing_other"], tool.run(self.case)["issues"])

    def test_literal_percent(self):
        self.assertEqual(tool.signature("%1$d%%"), {(1, "d")})
        self.assertIsNone(tool.signature("%tY"))

    def test_ambiguous(self):
        bad = '<resources><string name="a"/><string name="a"/></resources>'
        with self.assertRaises(ValueError):
            tool.run(dict(self.case, translated=bad))

    def test_indexed_reordering_and_literal_percent(self):
        self.case["translated"] = self.case["translated"].replace("%2$s", "%2$d %%")
        self.assertFalse(tool.run(self.case)["issues"])
