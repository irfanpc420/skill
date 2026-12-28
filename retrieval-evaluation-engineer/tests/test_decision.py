import json
from pathlib import Path
import unittest
from scripts import tool as lab


class DecisionTests(unittest.TestCase):
    def test_loss(self):
        case = json.loads(Path("examples/case.json").read_text(encoding="utf-8"))
        r = lab.run(case)["queries"][-1]
        self.assertEqual((r["lost_relevant"], r["unjudged"]), (["b"], ["a"]))

    def test_explicit_zero(self):
        case = json.loads(Path("examples/case.json").read_text(encoding="utf-8"))
        case["queries"][-1]["grades"]["a"] = 0
        self.assertFalse(lab.run(case)["queries"][-1]["unjudged"])
