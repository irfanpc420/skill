import json
from pathlib import Path
import unittest
from scripts.tool import run


class WorkflowTests(unittest.TestCase):
    def setUp(self):
        self.case = json.loads(Path("examples/case.json").read_text(encoding="utf-8"))

    def test_regression(self):
        report = run(self.case)
        self.assertEqual(report["median_delta_ms"], 49)
        self.assertEqual(report["verdict"], "regressed")

    def test_threshold(self):
        self.assertEqual(run(dict(self.case, max_increase_ms=49))["verdict"], "within")

    def test_mismatched_build(self):
        self.case["candidate"]["context"]["build"]["fingerprint"] = "another"
        self.assertEqual(run(self.case)["verdict"], "hold")

    def test_duplicate(self):
        self.case["baseline"]["benchmarks"] *= 2
        with self.assertRaises(ValueError):
            run(self.case)

    def test_wrong_params(self):
        self.case["selection"]["params"] = {}
        with self.assertRaises(ValueError):
            run(self.case)

    def test_few_runs(self):
        runs = self.case["baseline"]["benchmarks"][0]["metrics"]["timeToInitialDisplayMs"]["runs"]
        runs[:] = [10, 14]
        report = run(self.case)
        self.assertEqual(report["baseline"]["mad_ms"], 2)
        self.assertEqual(report["hold_reasons"], ["few_runs"])
        runs.append(float("nan"))
        with self.assertRaises(ValueError):
            run(self.case)
