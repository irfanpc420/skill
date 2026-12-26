import json
from pathlib import Path
import unittest

from scripts import tool


class WorkflowTests(unittest.TestCase):
    def setUp(self):
        self.case = json.loads(Path("examples/case.json").read_text(encoding="utf-8"))

    def test_nested(self):
        result = tool.run(self.case)
        self.assertEqual(result["multiple_versions"]["widget"], ["1.0.0", "2.0.0"])
        self.assertEqual(result["review_install_scripts"], ["node_modules/widget"])

    def test_same_version_drift(self):
        self.case["after"]["packages"]["node_modules/widget"] = {"version": "1.0.0", "resolved": "private"}
        result = tool.run(self.case)
        self.assertEqual(result["changed"][0]["fields"], ["resolved"])
        self.assertNotIn("private", str(result))

    def test_unsupported(self):
        self.case["after"]["lockfileVersion"] = 1
        with self.assertRaises(ValueError):
            tool.run(self.case)

    def test_identical(self):
        self.case["before"] = self.case["after"]
        self.assertEqual(tool.run(self.case)["review_install_scripts"], [])

    def test_scope(self):
        packages = self.case["after"]["packages"]
        packages["node_modules/@lab/w"] = {"version": "1"}
        packages["node_modules/t/node_modules/@lab/w"] = {"version": "2"}
        self.assertEqual(tool.run(self.case)["multiple_versions"]["@lab/w"], ["1", "2"])

    def test_source_change_with_same_version(self):
        key = "node_modules/widget"
        for side in ("before", "after"):
            self.case[side]["packages"][key] = dict(version="1.0.0", hasInstallScript=True,
                                                     resolved="https://example.invalid/"+side)
        report = tool.run(self.case)
        self.assertEqual(report["review_install_scripts"], [key])
        self.assertNotIn("https", str(report))
