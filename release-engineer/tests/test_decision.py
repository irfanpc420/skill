import json
from pathlib import Path
import unittest
from scripts import tool as lab


class DecisionTests(unittest.TestCase):
    def test_delta(self):
        base = lab.run(dict(files={"a": "1", "b": "2"}))
        r = lab.run(dict(files={"a": "3", "c": "2"}, baseline=base))
        self.assertEqual(r["delta"], dict(added=["c"], removed=["b"], modified=["a"]))

    def test_identical(self):
        case = json.loads(Path("examples/case.json").read_text(encoding="utf-8"))
        base = lab.run(case)
        self.assertFalse(any(lab.run(dict(case, baseline=base))["delta"].values()))
