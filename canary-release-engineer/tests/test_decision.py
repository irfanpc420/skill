import json
from pathlib import Path
import unittest
from scripts import tool as lab


class DecisionTests(unittest.TestCase):
    def test_missing(self):
        case = json.loads(Path("examples/case.json").read_text(encoding="utf-8"))
        case["windows"][-1]["start"] += 1
        last = lab.run(case)["windows"][-1]
        self.assertEqual((last["gap_before"], last["breach_streak"]), (1, 1))

    def test_empty(self):
        case = json.loads(Path("examples/case.json").read_text(encoding="utf-8"))
        case["windows"][0]["candidate"] = dict(requests=0, errors=0)
        self.assertIsNone(lab.run(case)["windows"][0]["observed_delta"])
