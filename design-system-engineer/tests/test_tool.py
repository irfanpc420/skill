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
