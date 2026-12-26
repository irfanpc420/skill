import json
from pathlib import Path
import unittest

from scripts import tool


class WorkflowTests(unittest.TestCase):
    def setUp(self):
        self.case = json.loads(Path("examples/case.json").read_text(encoding="utf-8"))

    def test_lost_worker(self):
        results = [x[2] for x in tool.run(self.case)["trace"]]
        self.assertEqual(results, ["created","claimed","claimed","stale","done"])

    def test_exhaustion(self):
        self.case["attempts"] = 1
        self.assertEqual(tool.run(self.case)["jobs_at_last_event_per_key"]["invoice"]["state"], "dead")

    def test_backoff(self):
        self.case["events"] = self.case["events"][:2] + [[1,"fail","invoice",1],[1,"claim","invoice",0],[2,"claim","invoice",0]]
        self.assertEqual([x[2] for x in tool.run(self.case)["trace"]][-3:], ["deferred","ignored","claimed"])

    def test_idle_key_expiry(self):
        self.case["events"] = self.case["events"][:2] + [[5, "enqueue", "other", 0]]
        report = tool.run(self.case)
        self.assertEqual(report["backlog"]["ready"], ["invoice", "other"])
        self.assertEqual(report["jobs_at_last_event_per_key"]["invoice"]["state"], "leased")

    def test_dead_at_horizon(self):
        self.case.update(events=self.case["events"][:2], attempts=1, as_of=5)
        self.assertEqual(tool.run(self.case)["backlog"]["dead"], ["invoice"])
        with self.assertRaises(ValueError):
            tool.run(dict(self.case, as_of=-1))

    def test_renewal_at_expiration(self):
        self.case["events"][2:2] = [[5, "renew", "invoice", 1]]
        result = tool.run(self.case)
        self.assertEqual(result["trace"][2][2], "stale")
        self.assertEqual(result["backlog"]["done"], ["invoice"])
