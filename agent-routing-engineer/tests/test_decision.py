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

    def test_regression(self):
        d = self.data
        result = run(d)
        self.assertEqual(result["cases"][1]["change"], "regression")

    def test_both_fixed(self):
        d = self.data
        d["route_cases"][1]["after"]["unavailable"] = True
        result = run(d)
        self.assertEqual(result["hold"], False)

    def test_extra(self):
        d = self.data
        d["route_cases"][0]["after"]["tools"].append("live.click")
        result = run(d)
        self.assertEqual(result["cases"][0]["after"]["unexpected"], ["live.click"])

    def test_duplicate(self):
        d = self.data
        d["route_cases"] *= 2
        with self.assertRaises(ValueError):
            run(d)
