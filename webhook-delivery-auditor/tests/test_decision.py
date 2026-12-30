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

    def test_watermark(self):
        d = self.data
        result = run(d)
        self.assertEqual(result["watermarks"]["p"], 4)

    def test_gap(self):
        d = self.data
        result = run(d)
        self.assertEqual(result["gaps"]["p"], [[5, 6]])

    def test_conflict(self):
        d = self.data
        d["webhook_events"][2]["payload"] = "x"
        result = run(d)
        self.assertEqual(result["conflicts"], [3])

    def test_bad_entity(self):
        d = self.data
        d["initial_versions"] = {}
        with self.assertRaises(ValueError):
            run(d)
