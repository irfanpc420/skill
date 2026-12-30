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
        self.assertEqual(result["segments"][0]["metrics"]["lcp_ms"]["p75"], 2500)

    def test_sparse(self):
        d = self.data
        result = run(d)
        self.assertEqual(
            result["segments"][0]["metrics"]["inp_ms"]["state"], "insufficient"
        )

    def test_slow(self):
        d = self.data
        d["vital_samples"][2]["lcp_ms"] = 4001
        result = run(d)
        self.assertEqual(result["segments"][0]["metrics"]["lcp_ms"]["state"], "poor")

    def test_negative(self):
        d = self.data
        d["vital_samples"][1]["cls"] = -1
        with self.assertRaises(ValueError):
            run(d)
