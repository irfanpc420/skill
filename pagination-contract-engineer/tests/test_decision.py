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
        self.assertEqual(result["duplicates"], ["b"])

    def test_clean(self):
        d = self.data
        d["cursor_pages"][1]["ids"] = ["c"]
        result = run(d)
        self.assertEqual(result["hold"], False)

    def test_loop(self):
        d = self.data
        d["cursor_pages"][1]["next"] = "n"
        result = run(d)
        self.assertEqual(result["issues"][0][1], "cursor_cycle")

    def test_bad_snapshot(self):
        d = self.data
        d["snapshot_ids"] *= 2
        with self.assertRaises(ValueError):
            run(d)
