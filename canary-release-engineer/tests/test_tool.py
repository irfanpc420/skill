import json
from pathlib import Path
import unittest
from scripts.tool import run


class WorkflowTests(unittest.TestCase):
    def setUp(self):
        self.case = json.loads(Path("examples/case.json").read_text(encoding="utf-8"))

    def test_alarm_latched(self):
        rows = self.case["windows"]
        rows.extend([dict(rows[0], start=180, end=240), dict(rows[0], start=240, end=300)])
        self.assertEqual(run(self.case)["recommendation"], "rollback_review")
        self.assertEqual(run(self.case)["first_stop_at"], 180)

    def test_advance(self):
        for w in self.case["windows"]:
            w["candidate"]["errors"] = 1
        self.assertEqual(run(self.case)["recommendation"], "advance_review")

    def test_insufficient(self):
        self.case["windows"][1]["candidate"] = dict(requests=0, errors=0)
        report = run(self.case)
        self.assertEqual(report["windows"][1]["state"], "low_traffic")
        self.assertEqual(report["recommendation"], "hold")

    def test_gap(self):
        self.case["windows"][2]["start"] += 1
        self.assertEqual(run(self.case)["recommendation"], "hold")

    def test_overlap(self):
        self.case["windows"][2]["start"] -= 1
        with self.assertRaises(ValueError):
            run(self.case)

    def test_invalid_rate(self):
        self.case["windows"][0]["control"]["errors"] = 1001
        with self.assertRaises(ValueError):
            run(self.case)

    def test_uncertain(self):
        self.case["windows"][2]["candidate"]["errors"] = 30
        self.assertEqual(run(self.case)["windows"][2]["state"], "uncertain")
