import json
from pathlib import Path
import unittest
from scripts import tool


class WorkflowTests(unittest.TestCase):
    def setUp(self):
        self.case = json.loads(Path("examples/case.json").read_text(encoding="utf-8"))

    def test_repeated_resumes(self):
        trials = tool.run(dict(self.case, policies=["idempotent"], resumes=5))["trials"]
        self.assertEqual(len(trials), 4)
        self.assertTrue(all(r["outcome"] == "verified" and r["writes"] == r["receipt"] == 1
                            for r in trials))

    def test_blind_retry(self):
        self.assertEqual(tool.trial("committed", "blind_retry", 2)["writes"], 2)

    def test_lost_receipt(self):
        result = tool.trial("committed", "uncertain", 2)
        self.assertIsNone(result["receipt"])
        self.assertEqual(result["outcome"], "uncertain")
        self.assertEqual(result["writes"], 1)

    def test_uncertain_before_dispatch(self):
        self.assertEqual(tool.trial("sent", "uncertain", 3)["writes"], 0)

    def test_durable_confirmation(self):
        self.assertEqual(tool.trial("confirmed", "blind_retry", 1)["outcome"], "verified")

    def test_limits(self):
        for opts in (dict(resumes=True), dict(resumes=0), dict(policies=["other"])):
            with self.assertRaises(ValueError):
                tool.run(dict(self.case, **opts))
