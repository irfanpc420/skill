import json
from pathlib import Path
import unittest

from scripts import tool


class WorkflowTests(unittest.TestCase):
    def setUp(self):
        self.case = json.loads(Path("examples/case.json").read_text(encoding="utf-8"))

    def test_critical_path(self):
        report = tool.run(self.case)
        self.assertEqual(report["critical_path"], ["build", "browser", "publish"])
        self.assertEqual(report["makespan"], 130)

    def test_one_runner(self):
        self.assertEqual(tool.run(dict(self.case, runners=1))["makespan"], 245)

    def test_cycle(self):
        self.case["jobs"]["build"]["needs"] = ["publish"]
        with self.assertRaises(ValueError):
            tool.run(self.case)

    def test_unknown(self):
        self.case["jobs"]["build"]["needs"] = ["docs"]
        with self.assertRaises(ValueError):
            tool.run(self.case)

    def test_capacity(self):
        with self.assertRaises(ValueError):
            tool.run(dict(self.case, runners=True))

    def test_ready_wait_excludes_prerequisites(self):
        schedule = tool.run(self.case)["schedule"]
        waits = {row["job"]: row["queue_seconds"] for row in schedule}
        self.assertEqual(waits["publish"], 0)
        self.assertGreater(waits["unit"], 0)
