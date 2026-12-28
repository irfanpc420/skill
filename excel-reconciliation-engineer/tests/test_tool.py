import json
from pathlib import Path
import unittest
from scripts import tool


class OfficeTests(unittest.TestCase):
    def setUp(self):
        self.case = json.loads(Path("examples/case.json").read_text(encoding="utf-8"))

    def test_text(self):
        from io import BytesIO
        from openpyxl import load_workbook
        self.case["left"].append(["=2+3","1.00"])
        w = load_workbook(BytesIO(tool.build(*tool.reconcile(self.case))))
        self.assertEqual(w["Full ledger"]["A4"].value,"001")
        self.assertEqual(w["Full ledger"]["A8"].data_type,"s")

    def test_precision(self):
        with self.assertRaises(ValueError):
            tool.cents("5.005")

    def test_gross(self):
        r = tool.reconcile(dict(self.case,left=[["a","1"],["b","-1"]],right=[]))[1]
        self.assertEqual((r["difference_cents"],r["gross_difference_cents"]),(0,200))

    def test_bad_key(self):
        with self.assertRaises(ValueError):
            tool.reconcile(dict(self.case,left=[[" a","5"]]))

    def test_exact(self):
        r = tool.reconcile(dict(self.case,left=self.case["right"]))[1]
        self.assertEqual(r["counts"],{"exact":4})

    def test_tolerance(self):
        with self.assertRaises(ValueError):
            tool.reconcile(dict(self.case,tolerance="-1"))
