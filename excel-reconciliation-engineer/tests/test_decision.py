import json
from pathlib import Path
import unittest
from scripts import tool


class OfficeTests(unittest.TestCase):
    def setUp(self):
        self.case = json.loads(Path("examples/case.json").read_text(encoding="utf-8"))

    def test_balance(self):
        rows, result = tool.reconcile(self.case)
        self.assertEqual(result["difference_cents"],-1806)
        self.assertEqual(result["counts"]["tolerance"],1)

    def test_duplicate(self):
        rows,_ = tool.reconcile(self.case)
        self.assertEqual(rows[-1][1],"ambiguous")
        self.assertEqual(rows[-1][4],0)
