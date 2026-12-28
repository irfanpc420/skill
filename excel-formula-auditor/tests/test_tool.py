import json
from pathlib import Path
import unittest
from scripts import tool


class OfficeTests(unittest.TestCase):
    def setUp(self):
        self.case = json.loads(Path("examples/case.json").read_text(encoding="utf-8"))

    def test_absolute(self):
        self.case["rows"] = [[1,2,"=A1*$B$1"],[3,4,"=A2*$B$1"]]
        r = tool.inspect(dict(self.case,fills=["C1:C2"],controls={}))
        self.assertEqual({i["reason"] for i in r["issues"]},{"cache_unknown"})

    def test_ref(self):
        self.case["rows"][2][2] = "=#REF!"
        self.assertIn("broken_reference", [i["reason"] for i in tool.inspect(self.case)["issues"]])

    def test_anchor(self):
        with self.assertRaises(ValueError):
            tool.inspect(dict(self.case,fills=["C3:C4"]))

    def test_control(self):
        r = tool.inspect(dict(self.case,controls={"A2":4}))
        self.assertIn("control_mismatch", [i["reason"] for i in r["issues"]])

    def test_gap(self):
        self.case["rows"][2][2] = None
        self.assertIn("gap", [i["reason"] for i in tool.inspect(self.case)["issues"]])

    def test_range(self):
        with self.assertRaises(ValueError):
            tool.inspect(dict(self.case,fills=["A1:C3"]))
