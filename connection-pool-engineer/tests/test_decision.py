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

    def test_deadline(self):
        d = self.data
        result = run(d)
        self.assertEqual(result["timeouts"], [2])

    def test_wait(self):
        d = self.data
        result = run(d)
        self.assertEqual(result["p95_wait_ms"], 5)

    def test_fleet(self):
        d = self.data
        d["pool_size"] = 2
        result = run(d)
        self.assertEqual(result["headroom"], -1)

    def test_invalid(self):
        d = self.data
        d["pool_size"] = False
        with self.assertRaises(ValueError):
            run(d)
