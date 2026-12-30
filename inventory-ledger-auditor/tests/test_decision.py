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

    def test_partial(self):
        d = self.data
        result = run(d)
        self.assertEqual(result["reserved"]["A"], 2)

    def test_duplicate(self):
        d = self.data
        d["movements"].append(d["movements"][1])
        result = run(d)
        self.assertEqual(result["issues"], [[3, "duplicate"]])

    def test_oversell(self):
        d = self.data
        d["opening_stock"]["A"] = 4
        result = run(d)
        self.assertEqual(result["issues"][0][1], "oversell")

    def test_negative(self):
        d = self.data
        d["movements"][1]["qty"] = -1
        with self.assertRaises(ValueError):
            run(d)
