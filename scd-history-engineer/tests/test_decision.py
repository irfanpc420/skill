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

    def test_overlap(self):
        d = self.data
        result = run(d)
        self.assertEqual(result["matches"]["f"], ["a", "b"])

    def test_end(self):
        d = self.data
        d["facts"][0]["at"] = 10
        result = run(d)
        self.assertEqual(result["matches"]["f"], ["b"])

    def test_gap(self):
        d = self.data
        d["versions"][1]["start"] = 11
        result = run(d)
        self.assertEqual(result["issues"][0]["kind"], "gap")

    def test_zero(self):
        d = self.data
        d["versions"][0]["end"] = 0
        with self.assertRaises(ValueError):
            run(d)
