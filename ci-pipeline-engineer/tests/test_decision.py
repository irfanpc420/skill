import json
from pathlib import Path
import unittest
from scripts import tool as lab


class DecisionTests(unittest.TestCase):
    def test_slack(self):
        case = json.loads(Path("examples/case.json").read_text(encoding="utf-8"))
        self.assertEqual(lab.run(case)["slack_seconds"]["unit"], 10)

    def test_tie(self):
        case = json.loads(Path("examples/case.json").read_text(encoding="utf-8"))
        case["jobs"]["unit"]["seconds"] = 80
        r = lab.run(case)["slack_seconds"]
        self.assertEqual(r["unit"], r["browser"])
