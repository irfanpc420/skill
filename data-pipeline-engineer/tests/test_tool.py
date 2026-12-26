import json
from pathlib import Path
import unittest

from scripts import tool


class WorkflowTests(unittest.TestCase):
    def setUp(self):
        self.case = json.loads(Path("examples/case.json").read_text(encoding="utf-8"))

    def test_reconcile(self):
        result = tool.run(self.case)
        self.assertEqual(result["input_rows"], 4)
        self.assertEqual(result["accepted"][0]["order"], "002")
        self.assertEqual(result["rejected"], [[3,"duplicate"],[4,"invalid_price"]])

    def test_precision(self):
        self.assertEqual(tool.convert("100000000000000000.50", "decimal"), "100000000000000000.50")

    def test_calendar(self):
        with self.assertRaises(ValueError):
            tool.convert("2025-02-29", "date")

    def test_conflicting_duplicate(self):
        item, = tool.run(self.case)["duplicates"]
        self.assertEqual(item, {"original": 2, "row": 3, "changed_columns": ["qty", "price"]})

    def test_normalized_decimal_key(self):
        case = {"schema": {"n": "decimal"}, "key": ["n"], "csv": "n\n1.0\n1.00"}
        self.assertEqual(tool.run(case)["duplicates"][0]["changed_columns"], [])
        self.assertEqual(tool.run(case)["accepted"], [{"n": "1.0"}])

    def test_invalid_first_row_does_not_claim_key(self):
        self.case["csv"] += "\n004,1,0.25,2026-05-02"
        report = tool.run(self.case)
        self.assertEqual(report["accepted"][-1]["order"], "004")
        self.assertEqual(len(report["accepted"])+len(report["rejected"]), report["input_rows"])
