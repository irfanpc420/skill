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

    def test_nulls(self):
        d = self.data
        result = run(d)
        self.assertEqual(result["risks"]["price"], ["new_nulls", "new_missing"])

    def test_bool(self):
        d = self.data
        d["current_rows"][0]["id"] = True
        result = run(d)
        self.assertEqual(result["risks"]["id"], ["boolean"])

    def test_stable(self):
        d = self.data
        d["current_rows"] = d["prior_rows"]
        result = run(d)
        self.assertEqual(result["hold"], False)

    def test_empty(self):
        d = self.data
        d["prior_rows"] = []
        with self.assertRaises(ValueError):
            run(d)
