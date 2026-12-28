import json
from pathlib import Path
import unittest
from scripts import tool as lab


class DecisionTests(unittest.TestCase):
    def test_alias(self):
        case = json.loads(Path("examples/case.json").read_text(encoding="utf-8"))
        r = lab.run(dict(case, themes={"night": {"paper": "#101112"}}))
        self.assertIn(["ink", "surface"], r["themes"]["night"]["regressions"])

    def test_cycle(self):
        case = json.loads(Path("examples/case.json").read_text(encoding="utf-8"))
        with self.assertRaises(ValueError):
            lab.run(dict(case, themes={"night": {"paper": "@surface"}}))
