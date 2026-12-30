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

    def test_impact(self):
        d = self.data
        result = run(d)
        self.assertEqual(result["stages"], [["orders"], ["daily"], ["board"]])

    def test_direct(self):
        d = self.data
        d["datasets"][2]["inputs"].append("orders")
        result = run(d)
        self.assertEqual(result["paths"]["board"], ["orders", "board"])

    def test_cycle(self):
        d = self.data
        d["datasets"][0]["inputs"] = ["board"]
        with self.assertRaises(ValueError):
            run(d)

    def test_unknown(self):
        d = self.data
        d["changed"] = ["gone"]
        with self.assertRaises(ValueError):
            run(d)
