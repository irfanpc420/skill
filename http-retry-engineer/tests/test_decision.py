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

    def test_delay(self):
        d = self.data
        result = run(d)
        self.assertEqual(result["trace"][1]["elapsed_ms"], 850)

    def test_deadline(self):
        d = self.data
        d["budget_ms"] = 949
        result = run(d)
        self.assertEqual(result["action"], "deadline")

    def test_unsafe(self):
        d = self.data
        d["replay_safe"] = False
        result = run(d)
        self.assertEqual(result["action"], "reconcile")

    def test_bad(self):
        d = self.data
        d["max_attempts"] = 0
        with self.assertRaises(ValueError):
            run(d)
