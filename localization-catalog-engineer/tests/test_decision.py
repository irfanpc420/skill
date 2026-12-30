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

    def test_fallback(self):
        d = self.data
        result = run(d)
        self.assertEqual(result["locales"]["fr-CA"]["inherited"], {"count": "fr"})

    def test_fixed(self):
        d = self.data
        d["locales"]["fr-CA"]["hello"] = "Hi {user}"
        result = run(d)
        self.assertEqual(result["hold"], False)

    def test_repeat(self):
        d = self.data
        d["locales"]["fr"]["hello"] = "{user}{user}"
        result = run(d)
        self.assertEqual(result["locales"]["fr"]["mismatch"], ["hello"])

    def test_cycle(self):
        d = self.data
        d["fallbacks"]["fr"] = "fr-CA"
        with self.assertRaises(ValueError):
            run(d)
