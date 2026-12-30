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

    def test_mode(self):
        d = self.data
        result = run(d)
        self.assertEqual(result["changes"]["bin/run"], ["mode", "mtime"])

    def test_time(self):
        d = self.data
        d["build_b"][0]["mode"] = "0755"
        result = run(d)
        self.assertEqual(result["timestamp_only"], ["bin/run"])

    def test_path(self):
        d = self.data
        d["build_a"][0]["path"] = "../app"
        with self.assertRaises(ValueError):
            run(d)

    def test_changed(self):
        d = self.data
        d["build_b"][0]["digest"] = "other"
        result = run(d)
        self.assertEqual(result["changes"]["bin/run"][0], "digest")
