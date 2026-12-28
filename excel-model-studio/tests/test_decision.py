import json
from pathlib import Path
import unittest
from scripts import tool
from io import BytesIO
from openpyxl import load_workbook


class OfficeTests(unittest.TestCase):
    def setUp(self):
        self.case = json.loads(Path("examples/case.json").read_text(encoding="utf-8"))

    def test_profit(self):
        raw, brief = tool.build(self.case)
        w = load_workbook(BytesIO(raw), data_only=True)
        self.assertEqual([w["Review"][c].value for c in ("B4","C4","D4")], [4350,6375,-2025])
        self.assertEqual(w["Sensitivity"]["C5"].value,4350)
        self.assertEqual(sum(r["forecast"] for r in brief["periods"]),4350)

    def test_high(self):
        self.case["scenario"] = "High"
        self.case["periods"][0]["units"] = 10
        row = tool.model(self.case)[0]
        self.assertEqual((row[3],row[6],row[7]),(12,-8100,-1500))
