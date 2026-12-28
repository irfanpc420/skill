import json
from pathlib import Path
import unittest
from scripts import tool as lab


class DecisionTests(unittest.TestCase):
    def test_recorded(self):
        case = json.loads(Path("examples/case.json").read_text(encoding="utf-8"))
        b = lab.run(case)["windows"][0]["by_basis"]
        self.assertEqual(b["deadline"]["late_fraction"], .75)
        self.assertIsNone(b["fallback"]["late_fraction"])

    def test_fallback(self):
        case = json.loads(Path("examples/case.json").read_text(encoding="utf-8"))
        case["dump"] = case["dump"].replace("FrameDeadline", "Unused")
        self.assertEqual(lab.run(case)["windows"][0]["by_basis"]["fallback"]["count"], 4)
