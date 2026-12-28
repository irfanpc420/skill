import json
from pathlib import Path
import unittest
from scripts import tool as lab


class DecisionTests(unittest.TestCase):
    def test_retry(self):
        case = json.loads(Path("examples/case.json").read_text(encoding="utf-8"))
        self.assertEqual(lab.run(dict(case, goals=["Ready"]))["goal_paths"]["Failed"], ["Retry", "Success"])

    def test_trap(self):
        case = json.loads(Path("examples/case.json").read_text(encoding="utf-8"))
        case["transitions"] = [t for t in case["transitions"] if t[1]!="Retry"]
        case["trace"] = []
        self.assertEqual(lab.run(dict(case, goals=["Ready"]))["trapped"], ["Failed"])
