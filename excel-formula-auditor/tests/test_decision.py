import json
from pathlib import Path
import unittest
from scripts import tool


class OfficeTests(unittest.TestCase):
    def setUp(self):
        self.case = json.loads(Path("examples/case.json").read_text(encoding="utf-8"))

    def test_drift(self):
        issues = tool.inspect(self.case)["issues"]
        self.assertEqual([x["cell"] for x in issues if x["reason"]=="formula_drift"],["C4"])

    def test_overwrite(self):
        self.assertIn("hardcoded",[i["reason"] for i in tool.inspect(self.case)["issues"]])
