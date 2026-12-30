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

    def test_escape(self):
        d = self.data
        result = run(d)
        self.assertEqual(result["errors"][0]["step"], 3)

    def test_fix(self):
        d = self.data
        d["focus_trace"][2]["focus"] = "cancel"
        result = run(d)
        self.assertEqual(result["hold"], False)

    def test_close(self):
        d = self.data
        d["focus_trace"][-1]["focus"] = "ok"
        result = run(d)
        self.assertEqual(result["errors"][-1]["expected"], "open")

    def test_end(self):
        d = self.data
        d["focus_trace"].pop()
        with self.assertRaises(ValueError):
            run(d)
