import json
from pathlib import Path
import unittest

from scripts import tool


class WorkflowTests(unittest.TestCase):
    def setUp(self):
        self.case = json.loads(Path("examples/case.json").read_text(encoding="utf-8"))

    def test_independent_oracle(self):
        from itertools import product, combinations
        axes = self.case["axes"]
        valid = [dict(zip(axes, row)) for row in product(*axes.values()) if row[:2] != ("Firefox","phone")]
        def pairs(rows):
            return {pair for row in rows for pair in combinations(row.items(), 2)}
        chosen = tool.run(self.case)["cases"]
        self.assertEqual(pairs(chosen), pairs(valid))
        self.assertTrue(all(row in valid for row in chosen))

    def test_two_axes(self):
        case = {"axes":{"a":["1","2"],"b":["x","y"]},"exclude":[]}
        self.assertEqual(len(tool.run(case)["cases"]),4)

    def test_bad_rule(self):
        self.case["exclude"] = [{"os":"iOS"}]
        with self.assertRaises(ValueError):
            tool.run(self.case)

    def test_pin_failed_device(self):
        row = dict(browser="Chromium", network="offline", device="phone", language="bn")
        result = tool.run(dict(self.case, pinned=[row]))
        self.assertEqual(result["cases"][0], row)
        self.assertEqual(result["cases"].count(row), 1)

    def test_excluded_pin(self):
        row = dict(browser="Firefox", network="offline", device="phone", language="bn")
        with self.assertRaises(ValueError):
            tool.run(dict(self.case, pinned=[row]))

    def test_infeasible_level_visible(self):
        self.case["exclude"].append({"browser": "Firefox"})
        result = tool.run(self.case)
        self.assertEqual(result["unused_levels"], [["browser", "Firefox"]])
        self.assertEqual(result["feasible"], 16)
