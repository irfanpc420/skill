import json
from pathlib import Path
import unittest

from scripts import tool


class WorkflowTests(unittest.TestCase):
    def setUp(self):
        self.case = json.loads(Path("examples/case.json").read_text(encoding="utf-8"))

    def test_filter(self):
        self.assertEqual(tool.run(self.case), [{"id":"O1","amount":50}])

    def test_missing_vs_null(self):
        self.case["where"] = {"missing":None}
        self.assertEqual(tool.run(self.case), [])

    def test_process(self):
        import sys, subprocess
        raw = json.dumps(self.case["rows"][0]) + "\ninvalid\n"
        p = subprocess.run([sys.executable,"-B","scripts/filter_rows.py","examples/case.json"],
                           input=raw,text=True,capture_output=True)
        self.assertEqual(p.returncode,1)
        self.assertEqual(json.loads(p.stdout)["id"],"O1")
        self.assertIn("row 2",p.stderr)

    def test_aliases(self):
        self.case["rename"] = {"id": "orderId"}
        self.assertEqual(tool.run(self.case)[0]["orderId"], "O1")
        self.case["rename"]["id"] = "amount"
        with self.assertRaises(ValueError):
            tool.run(self.case)

    def test_nested_boolean_is_not_integer(self):
        spec = {"where": {"v": [{"ok": True}]}, "select": ["v"]}
        self.assertIsNone(tool.transform(spec, {"v": [{"ok": 1}]}))

    def test_repeated_rows_preserve_order(self):
        rows = self.case["rows"]
        rows.extend([dict(rows[0], id="O3"), rows[0]])
        self.assertEqual([r["id"] for r in tool.run(self.case)], ["O1", "O3", "O1"])
