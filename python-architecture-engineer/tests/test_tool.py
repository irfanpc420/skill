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

    def test_shortest_import_path(self):
        case = {"changed": ["d"], "modules": {"a": "import b,c", "b": "import c",
                                               "c": "import d", "d": ""}}
        self.assertEqual(tool.run(case)["next_dependency"], {"a": "c", "b": "c", "c": "d", "d": None})

    def test_cycle_has_exit(self):
        report = tool.run(self.case)
        self.assertEqual(report["next_dependency"]["ui"], "billing.totals")
        self.assertIsNone(report["next_dependency"]["pricing.rules"])

    def test_remove_back_edge(self):
        self.case["modules"]["pricing.rules"] = "import decimal"
        result = tool.run(self.case)
        self.assertFalse(result["cycles"])
        self.assertEqual(set(result["affected"]), {"pricing.rules", "billing.totals", "ui"})
