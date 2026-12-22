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
