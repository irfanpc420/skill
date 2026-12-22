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
