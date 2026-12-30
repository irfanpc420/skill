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

    def test_eligible(self):
        d = self.data
        result = run(d)
        self.assertEqual(result["recommended"], "trial")

    def test_price(self):
        d = self.data
        d["model_runs"][2]["micro_usd"] = None
        result = run(d)
        self.assertEqual(result["recommended"], None)

    def test_missing(self):
        d = self.data
        d["model_runs"].pop(2)
        result = run(d)
        self.assertEqual(result["routes"][1]["blocked"][0], "missing")

    def test_limit(self):
        d = self.data
        d["p95_limit_ms"] = 1699
        result = run(d)
        self.assertEqual(result["recommended"], None)

    def test_repeat(self):
        d = self.data
        d["model_runs"].append(d["model_runs"][1])
        with self.assertRaises(ValueError):
            run(d)
