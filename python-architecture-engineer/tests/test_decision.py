import json
from pathlib import Path
import unittest
from scripts import tool as lab


class DecisionTests(unittest.TestCase):
    def test_indirect(self):
        case = json.loads(Path("examples/case.json").read_text(encoding="utf-8"))
        r = lab.run(dict(case, forbidden_imports=[["ui", "pricing.rules"]]))
        self.assertEqual(r["violations"], [["ui", "billing.totals", "pricing.rules"]])

    def test_unrelated(self):
        case = json.loads(Path("examples/case.json").read_text(encoding="utf-8"))
        self.assertFalse(lab.run(dict(case, forbidden_imports=[["ui", "reports"]]))["violations"])
