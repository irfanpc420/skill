import json
from pathlib import Path
import unittest
from scripts import tool as lab


class DecisionTests(unittest.TestCase):
    def test_renewed(self):
        case = json.loads(Path("examples/case.json").read_text(encoding="utf-8"))
        case.update(events=case["events"][:2]+[[4, "renew", "invoice", 1]], as_of=5)
        self.assertEqual(lab.run(case)["timers"][0]["at"], 9)

    def test_retry_due(self):
        case = json.loads(Path("examples/case.json").read_text(encoding="utf-8"))
        case.update(events=case["events"][:2]+[[1, "fail", "invoice", 1]], as_of=1)
        self.assertEqual(lab.run(case)["timers"][0]["reason"], "retry")
        self.assertFalse(lab.run(dict(case, as_of=2))["timers"])
