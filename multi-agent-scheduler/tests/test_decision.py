import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from scripts.tool import run


class DecisionTests(unittest.TestCase):
    def setUp(self):
        self.data = json.loads(Path("examples/case.json").read_text(encoding="utf-8"))

    def test_duplicate_input(self):
        with tempfile.TemporaryDirectory() as folder:
            target = Path(folder) / "bad input.json"
            target.write_text('{"test":1,"test":2}', encoding="utf-8")
            result = subprocess.run(
                [sys.executable, "-B", "scripts/tool.py", str(target)],
                capture_output=True,
                text=True,
                timeout=10,
            )
            self.assertEqual(result.returncode, 2)
            self.assertIn("Duplicate JSON key", result.stderr)
            self.assertFalse(result.stdout)

    def test_locks(self):
        d = self.data
        result = run(d)
        self.assertEqual(result["seconds"], 12)

    def test_independent(self):
        d = self.data
        d["agent_jobs"][1]["locks"] = []
        result = run(d)
        self.assertEqual(result["seconds"], 9)

    def test_serial(self):
        d = self.data
        d["workers"] = 1
        result = run(d)
        self.assertEqual(result["seconds"], 15)

    def test_cycle(self):
        d = self.data
        d["agent_jobs"][0]["needs"] = ["test"]
        with self.assertRaises(ValueError):
            run(d)

    def test_critical(self):
        d = self.data
        result = run(d)
        self.assertEqual(result["critical_seconds"], 8)

    def test_generated_dependency_and_resource_invariants(self):
        import random

        rng = random.Random(107)
        for _ in range(80):
            workers = rng.randint(1, 5)
            jobs = {}
            for i in range(18):
                jobs[str(i)] = dict(
                    id=str(i),
                    seconds=rng.randint(1, 8),
                    needs=[k for k in jobs if rng.random() < 0.12],
                    locks=[k for k in ("ui", "server", "db") if rng.random() < 0.25],
                )
            result = run(dict(agent_jobs=list(jobs.values()), workers=workers))
            trace = {row["id"]: row for row in result["schedule"]}
            self.assertEqual(jobs.keys(), trace.keys())
            self.assertLessEqual(result["lower_bound"], result["seconds"])
            self.assertLessEqual(result["seconds"], result["serial_seconds"])
            for k, r in trace.items():
                self.assertEqual(r["end"] - r["start"], jobs[k]["seconds"])
                self.assertTrue(
                    all(trace[p]["end"] <= r["start"] for p in jobs[k]["needs"])
                )
                running = [
                    jobs[j]
                    for j, t in trace.items()
                    if t["start"] <= r["start"] < t["end"]
                ]
                self.assertLessEqual(len(running), workers)
                locks = [v for job in running for v in job["locks"]]
                self.assertEqual(len(locks), len(set(locks)))
