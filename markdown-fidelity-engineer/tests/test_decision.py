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

    def test_nested(self):
        d = self.data
        result = run(d)
        self.assertEqual(result["chunks"][0]["errors"], ["markup_in_code"])

    def test_missing(self):
        d = self.data
        result = run(d)
        self.assertEqual(result["missing_or_reordered"], [1])

    def test_unicode(self):
        d = self.data
        d.update(chunks=["🙂"], literal_checks=["🙂"], limit_utf16=1)
        result = run(d)
        self.assertEqual(result["chunks"][0]["errors"], ["over_limit"])

    def test_split(self):
        d = self.data
        d.update(chunks=["a*b", "*c🙂echo &amp;"])
        result = run(d)
        self.assertEqual(result["hold"], False)

    def test_order(self):
        d = self.data
        d.update(surface="cli", chunks=["aa"], literal_checks=["aa", "aa"])
        result = run(d)
        self.assertEqual(result["missing_or_reordered"], [2])
