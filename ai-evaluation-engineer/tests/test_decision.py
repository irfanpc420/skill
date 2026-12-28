import json
from pathlib import Path
import unittest
from scripts import tool as lab


class DecisionTests(unittest.TestCase):
    def test_critical_overrides(self):
        case = json.loads(Path("examples/case.json").read_text(encoding="utf-8"))
        self.assertEqual(lab.run(case)["decision"], "block")

    def test_interval(self):
        scores = {str(i): 1 for i in range(24)}
        data = dict(baseline=scores, candidate=scores, critical=[])
        self.assertEqual(lab.run(data)["decision"], "within_margin")
        data["candidate"] = dict(scores, x=0)
        data["baseline"] = dict(scores, x=1)
        self.assertEqual(lab.run(data)["decision"], "inconclusive")
        self.assertEqual(lab.run(dict(data, allowed_loss=.25))["decision"], "within_margin")
