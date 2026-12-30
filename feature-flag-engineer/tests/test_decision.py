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

    def test_boundary(self):
        d = self.data
        result = run(d)
        self.assertEqual(result["issues"][0][2], "unexpected_on")

    def test_kill(self):
        d = self.data
        result = run(d)
        self.assertEqual(result["issues"][-1][2], "unexpected_on")

    def test_stable(self):
        d = self.data
        d["flag_stages"][1]["decisions"][0]["bucket"] = 1000
        result = run(d)
        self.assertEqual(len(result["issues"]), 2)

    def test_invalid(self):
        d = self.data
        d["flag_stages"][0]["basis_points"] = 10001
        with self.assertRaises(ValueError):
            run(d)
