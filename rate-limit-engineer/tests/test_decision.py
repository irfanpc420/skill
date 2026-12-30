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

    def test_order(self):
        d = self.data
        result = run(d)
        self.assertEqual(
            [r["admit"] for r in result["decisions"]], [True, False, True, False]
        )

    def test_refill(self):
        d = self.data
        d["arrivals"][-1]["ms"] = 1000
        result = run(d)
        self.assertEqual(result["accepted"], 3)

    def test_burst(self):
        d = self.data
        d["arrivals"][0]["cost"] = 4
        result = run(d)
        self.assertEqual(result["decisions"][0]["retry_ms"], None)

    def test_negative(self):
        d = self.data
        d["arrivals"][1]["ms"] = -1
        with self.assertRaises(ValueError):
            run(d)

    def test_fractional_refills_against_reference(self):
        from fractions import Fraction
        import random

        rng = random.Random(971)
        clock = 0
        rows = []
        expected = []
        available, prior = {}, {}
        for _ in range(500):
            clock += rng.randint(0, 250)
            who = rng.choice("abc")
            cost = rng.randint(1, 3)
            rows.append(dict(ms=clock, tenant=who, cost=cost))
            for key, rate, cap in [(None, 8, 7), (who, 3, 2)]:
                added = Fraction((clock - prior.get(key, 0)) * rate, 1000)
                available[key] = min(cap, available.get(key, cap) + added)
                prior[key] = clock
            admitted = min(available[None], available[who]) >= cost
            expected.append(admitted)
            if admitted:
                available[None] -= cost
                available[who] -= cost
        result = run(
            dict(
                arrivals=rows,
                global_bucket=dict(capacity=7, per_second=8),
                tenant_bucket=dict(capacity=2, per_second=3),
            )
        )
        self.assertEqual([r["admit"] for r in result["decisions"]], expected)
