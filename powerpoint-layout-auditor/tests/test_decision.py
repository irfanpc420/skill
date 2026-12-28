import json
from pathlib import Path
import unittest
from scripts import tool


class OfficeTests(unittest.TestCase):
    def setUp(self):
        self.case = json.loads(Path("examples/case.json").read_text(encoding="utf-8"))

    def test_intersection(self):
        r = tool.scan(self.case)
        self.assertIn("intersection",[i["issue"] for i in r["findings"]])

    def test_touch(self):
        rows = [["a",0,0,1,1,12],["b",1,0,2,1,12]]
        self.assertFalse(tool.analyze(1,rows,3,2,12))
