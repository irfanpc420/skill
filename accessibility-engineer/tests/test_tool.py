import json
from pathlib import Path
import unittest

from scripts import tool


class WorkflowTests(unittest.TestCase):
    def setUp(self):
        self.case = json.loads(Path("examples/case.json").read_text(encoding="utf-8"))

    def test_broken_targets(self):
        issues = tool.run(self.case)["issues"]
        self.assertEqual([x["rule"] for x in issues], ["unresolved_for", "unresolved_aria-describedby"])

    def test_forward_reference(self):
        case = {"html": '<label for="a">A</label><input id="a">'}
        self.assertEqual(tool.run(case)["issues"], [])

    def test_decorative(self):
        report = tool.run({"html": '<img alt=""><img>'})
        self.assertEqual(report["issues"], [{"line": 1, "rule": "missing_alt"}])

    def test_repeated_id(self):
        result = tool.run({"html": '<p id="a"></p>\n<p id="a"></p>'})
        self.assertEqual(result["issues"], [{"line": 2, "rule": "duplicate_id"}])

    def test_keyboard(self):
        report = tool.run({"html": '<div tabindex="-1"></div><div tabindex="2"></div>'})
        self.assertEqual(len(report["issues"]), 1)

    def test_labelable(self):
        for tag in ('<div id="a">', '<input id="a" type="HIDDEN">'):
            issues = tool.run({"html": '<label for="a">A</label>' + tag})["issues"]
            self.assertEqual(issues[0]["rule"], "non_labelable_target")
