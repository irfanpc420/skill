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

    def test_watermark(self):
        d = self.data
        result = run(d)
        self.assertEqual(result["safe_next"], 41)

    def test_stale(self):
        d = self.data
        result = run(d)
        self.assertEqual(
            [x["code"] for x in result["issues"]], ["unsafe_offset", "duplicate_start"]
        )

    def test_uncertain(self):
        d = self.data
        a = d["delivery_events"]
        d["delivery_events"] = a[:3] + a[5:] + [dict(kind="decide", id=41)]
        d["delivery_events"].append(a[-1])
        result = run(d)
        self.assertEqual(result["issues"][0]["code"], "ambiguous_retry")

    def test_rejection(self):
        d = self.data
        a = d["delivery_events"]
        d["delivery_events"] = a[:3] + a[5:] + [dict(kind="decide", id=41)]
        d["delivery_events"] += [
            dict(a[-1], kind="rejected"),
            a[-1],
            dict(a[-1], kind="confirmed"),
            a[3],
        ]
        result = run(d)
        self.assertEqual(result["hold"], False)

    def test_bad_id(self):
        d = self.data
        d["telegram_batch"] = [44, 41]
        with self.assertRaises(ValueError):
            run(d)

    def test_unretried_rejection(self):
        data = dict(
            telegram_batch=[3],
            delivery_events=[
                dict(kind="start", id=3),
                dict(kind="send", id=3, part="x"),
                dict(kind="rejected", id=3, part="x"),
                dict(kind="decide", id=3),
            ],
        )
        result = run(data)
        self.assertTrue(result["hold"])
        self.assertEqual(result["rejected"], [[3, "x"]])
