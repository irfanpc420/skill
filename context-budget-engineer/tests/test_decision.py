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

    def test_closure(self):
        d = self.data
        result = run(d)
        self.assertEqual(result["kept"], ["rules", "call", "now"])

    def test_over(self):
        d = self.data
        d["limit_tokens"] = 1149
        result = run(d)
        self.assertEqual(result["shortfall"], 1)

    def test_boundary(self):
        d = self.data
        d["limit_tokens"] = 1150
        result = run(d)
        self.assertEqual(result["spare"], 0)

    def test_prefix(self):
        d = self.data
        result = run(d)
        self.assertEqual(result["shared_prefix_tokens"], 200)

    def test_future(self):
        d = self.data
        d["context_blocks"][0]["needs"] = ["now"]
        with self.assertRaises(ValueError):
            run(d)
