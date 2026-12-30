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

    def test_area(self):
        d = self.data
        result = run(d)
        self.assertEqual(result["samples"][0]["overlaps"][0][2], 480)

    def test_edge(self):
        d = self.data
        d["layout_samples"][0]["boxes"][1]["x"] = 132
        result = run(d)
        self.assertEqual(result["hold"], False)

    def test_missing(self):
        d = self.data
        d["layout_samples"][0]["boxes"] = []
        result = run(d)
        self.assertEqual(result["samples"][0]["missing"], ["help", "submit"])

    def test_invalid(self):
        d = self.data
        d["layout_samples"][0]["boxes"][0]["h"] = 0
        with self.assertRaises(ValueError):
            run(d)
