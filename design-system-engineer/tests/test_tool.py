import json
from pathlib import Path
import unittest

from scripts import tool


class WorkflowTests(unittest.TestCase):
    def setUp(self):
        self.case = json.loads(Path("examples/case.json").read_text(encoding="utf-8"))

    def test_thresholds(self):
        result = tool.run(self.case)
        self.assertEqual([r["passes"] for r in result["contrast"]], [True, False])
        self.assertIn("token_surface = Color(0xFFFFFFF3)", result["compose"])

    def test_loop(self):
        self.case["colors"]["paper"] = "@surface"
        with self.assertRaises(ValueError):
            tool.run(self.case)

    def test_ratio(self):
        self.assertAlmostEqual(tool.luminance("#FFFFFF"), 1)

    def test_existing_alternative(self):
        result = tool.run(self.case)["contrast"][1]
        self.assertEqual([a["foreground"] for a in result["alternatives"]], ["ink"])

    def test_no_passing_option(self):
        self.case["pairs"] = [["accent", "surface", 21]]
        self.assertEqual(tool.run(self.case)["contrast"][0]["alternatives"], [])
