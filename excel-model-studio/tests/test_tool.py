import json
from pathlib import Path
import unittest
from scripts import tool
from io import BytesIO
from openpyxl import load_workbook


class OfficeTests(unittest.TestCase):
    def setUp(self):
        self.case = json.loads(Path("examples/case.json").read_text(encoding="utf-8"))

    def test_references(self):
        w = load_workbook(BytesIO(tool.build(self.case)[0]))
        self.assertEqual(w["Model"]["G4"].value,"=E4-F4-Driver_fixed")
        self.assertIn("Driver_price",w.defined_names)
        self.assertEqual(len(w["Review"]._charts),1)
        self.assertTrue(w["Inputs"].data_validations.count)

    def test_literal(self):
        self.case["periods"][0]["label"] = "=2+3"
        self.assertEqual(load_workbook(BytesIO(tool.build(self.case)[0]))["Model"]["A4"].data_type,"s")

    def test_negative(self):
        with self.assertRaises(ValueError):
            tool.model(dict(self.case, cost=-1))

    def test_duplicate(self):
        self.case["periods"] *= 2
        with self.assertRaises(ValueError):
            tool.model(self.case)

    def test_zero(self):
        row = tool.model(dict(self.case,fixed=0,cost=120))[0]
        self.assertEqual(row[6:], [0,0,0])

    def test_unknown(self):
        with self.assertRaises(KeyError):
            tool.model(dict(self.case,scenario="Extreme"))
