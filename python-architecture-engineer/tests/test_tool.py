import json
from pathlib import Path
import unittest

from scripts import tool


class WorkflowTests(unittest.TestCase):
    def setUp(self):
        self.case = json.loads(Path("examples/case.json").read_text(encoding="utf-8"))

    def test_cycles(self):
        r = tool.run(self.case)
        self.assertEqual(r["cycles"], [["billing.totals","pricing.rules"]])
        self.assertEqual(r["affected"], ["billing.totals","pricing.rules","ui"])

    def test_relative(self):
        case = {"modules":{"a.one":"from . import two","a.two":"x=1"},"changed":["a.two"]}
        self.assertIn("a.one", tool.run(case)["affected"])

    def test_no_execution(self):
        self.case["modules"]["ui"] = "raise RuntimeError()"
        self.assertNotIn("ui", tool.run(self.case)["affected"])
