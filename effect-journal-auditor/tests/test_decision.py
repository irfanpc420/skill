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

    def test_stale(self):
        d = self.data
        result = run(d)
        self.assertEqual(result["issues"][0]["code"], "stale_reference")

    def test_uncertain(self):
        d = self.data
        d["journal_events"].pop()
        result = run(d)
        self.assertEqual(result["unresolved"], ["save"])

    def test_reconcile(self):
        d = self.data
        d["journal_events"].pop()
        d["journal_events"] += [
            dict(kind=k, op="save", receipt="R") for k in ("receipt", "return")
        ]
        result = run(d)
        self.assertEqual(result["hold"], False)

    def test_repeat(self):
        d = self.data
        d["journal_events"].pop()
        d["journal_events"].append(d["journal_events"][2])
        result = run(d)
        self.assertEqual(result["issues"][0]["code"], "repeat_dispatch")

    def test_payload(self):
        d = self.data
        d["journal_events"][2]["payload"] = "other"
        result = run(d)
        self.assertEqual(result["issues"][0]["code"], "payload_changed")
