import json
from pathlib import Path
import unittest
from scripts import tool as lab


class DecisionTests(unittest.TestCase):
    def test_tail_only(self):
        case = json.loads(Path("examples/case.json").read_text(encoding="utf-8"))
        r = lab.run(dict(case, max_increase_ms=50, max_p90_increase_ms=39))
        self.assertEqual(r["breaches"], ["p90"])
        self.assertEqual(r["verdict"], "regressed")

    def test_boundary(self):
        case = json.loads(Path("examples/case.json").read_text(encoding="utf-8"))
        self.assertEqual(lab.run(dict(case, max_increase_ms=50, max_p90_increase_ms=40))["verdict"], "within")
