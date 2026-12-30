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

    def test_writer(self):
        d = self.data
        result = run(d)
        self.assertEqual(result["issues"][0]["writer"], "old")

    def test_switch(self):
        d = self.data
        d["rollout_stages"][0].update(live=["new"], rollback=["old"])
        result = run(d)
        self.assertEqual(result["hold"], False)

    def test_backfill(self):
        d = self.data
        d["rollout_stages"][0]["backfilled"] = ["a"]
        result = run(d)
        self.assertEqual(result["issues"][0]["code"], "backfill")

    def test_unknown(self):
        d = self.data
        d["rollout_stages"][0]["live"] = ["v4"]
        with self.assertRaises(ValueError):
            run(d)
