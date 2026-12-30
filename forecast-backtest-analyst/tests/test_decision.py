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

    def test_wape(self):
        d = self.data
        result = run(d)
        self.assertEqual(result["overall"]["candidate"]["wape"], 0.3)

    def test_empty_volume(self):
        d = self.data
        result = run(d)
        self.assertEqual(result["horizons"]["2"]["candidate"]["wape"], None)

    def test_leak(self):
        d = self.data
        d["forecast_rows"][0]["cutoff"] = 2
        with self.assertRaises(ValueError):
            run(d)

    def test_duplicate(self):
        d = self.data
        d["forecast_rows"] *= 2
        with self.assertRaises(ValueError):
            run(d)
