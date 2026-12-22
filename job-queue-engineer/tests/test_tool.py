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
