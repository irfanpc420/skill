import json
from pathlib import Path
import unittest
from scripts import tool as lab


class DecisionTests(unittest.TestCase):
    def test_policy(self):
        case = json.loads(Path("examples/case.json").read_text(encoding="utf-8"))
        self.assertIn(["items", "missing_quantity", "few"], lab.run(dict(case, required_quantities=["few"]))["issues"])

    def test_typo(self):
        case = json.loads(Path("examples/case.json").read_text(encoding="utf-8"))
        case["translated"] = case["translated"].replace("other", "others")
        self.assertIn(["items", "invalid_quantity", "others"], lab.run(case)["issues"])
