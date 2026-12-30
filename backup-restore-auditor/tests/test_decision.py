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

    def test_missing(self):
        d = self.data
        result = run(d)
        self.assertEqual(result["unverified"], ["balance"])

    def test_pass(self):
        d = self.data
        d["verified_at"] = 1560
        d["checks"]["balance"] = True
        result = run(d)
        self.assertEqual(result["hold"], False)

    def test_gap(self):
        d = self.data
        d["backup_chain"][1]["start"] = 901
        result = run(d)
        self.assertEqual(result["loss_s"], None)

    def test_future(self):
        d = self.data
        d["backup_chain"][1]["end"] = 1201
        with self.assertRaises(ValueError):
            run(d)
