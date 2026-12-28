import json
from pathlib import Path
import unittest
from scripts import tool as lab


class DecisionTests(unittest.TestCase):
    def test_drift(self):
        a = dict(lockfileVersion=3, packages={"node_modules/x": dict(version="1", integrity="old")})
        b = dict(lockfileVersion=3, packages={"node_modules/x": dict(version="1")})
        self.assertEqual(len(lab.run(dict(before=a, after=b))["source_review"]), 2)

    def test_stable(self):
        case = json.loads(Path("examples/case.json").read_text(encoding="utf-8"))
        self.assertFalse(lab.run(dict(before=case["before"], after=case["before"]))["source_review"])
