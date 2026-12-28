import json
from pathlib import Path
import unittest
from scripts import tool


class OfficeTests(unittest.TestCase):
    def setUp(self):
        self.case = json.loads(Path("examples/case.json").read_text(encoding="utf-8"))

    def test_compile(self):
        m = tool.compile_m(self.case)
        self.assertIn('{"Invoice", type text}',m)
        self.assertIn("Table.Distinct",m)
        self.assertIn("Int64.Type",m)

    def test_traversal(self):
        with self.assertRaises(ValueError):
            tool.validate(dict(self.case,files=["../north.csv"]))

    def test_key_type(self):
        with self.assertRaises(ValueError):
            tool.validate(dict(self.case,keys=["Units"]))

    def test_drift(self):
        self.case["columns"]["State"] = "text"
        with self.assertRaisesRegex(ValueError,"Schema"):
            tool.preflight(self.case,Path("examples"))

    def test_bad_type(self):
        self.case["columns"]["Posted"] = "integer"
        with self.assertRaises(ValueError):
            tool.preflight(self.case,Path("examples"))

    def test_reserved(self):
        self.case["columns"]["SourceFile"] = "text"
        with self.assertRaises(ValueError):
            tool.compile_m(self.case)
