import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import tool


class TestAnalysis(unittest.TestCase):
    def setUp(self):
        self.path = ROOT / "examples" / "case.json"
        self.config = json.loads(self.path.read_text(encoding="utf-8"))
        self.rows = tool.read_csv(self.path.with_name(tool.FILE))

    def result(self, **changes):
        return tool.analyze({**self.config, **changes}, self.rows)

    def test_no_implicit_defaults(self):
        with self.assertRaises(ValueError):
            self.result(typo="bad")

    def test_row_order(self):
        expected = self.result()
        self.rows.reverse()
        actual = self.result()
        for item in (expected, actual):
            item.get("audit", {}).pop("input_reversals", None)
        self.assertEqual(expected, actual)

    def test_input_width(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / tool.FILE
            path.write_text(",".join(tool.COLUMNS) + "\nshort,row\n")
            with self.assertRaisesRegex(ValueError, "line 2"):
                tool.read_csv(path)

    def test_cli_from_elsewhere(self):
        with tempfile.TemporaryDirectory() as d:
            dest = Path(d) / "saved report.json"
            cmd = [sys.executable, "-B", str(ROOT / "scripts/tool.py"),
                   str(self.path), "--out", str(dest)]
            subprocess.run(cmd, cwd=d, check=True)
            self.assertEqual(self.result(), json.loads(dest.read_text()))
            self.assertEqual(subprocess.run(cmd, cwd=d, capture_output=True).returncode, 2)

    def test_accounting(self):
        r = self.result()
        self.assertEqual(r["status"], "ready")
        self.assertEqual(sum(r["counts"].values()), 466)
        self.assertEqual(r["audit"]["rows"], 466+2+1)

    def test_conflict(self):
        self.rows[-1]["user"] = "other"
        with self.assertRaisesRegex(ValueError, "Conflicting"):
            self.result()

    def test_offset_retry(self):
        self.rows.append(dict(self.rows[0], at="2026-04-01T10:01:00+01:00"))
        self.assertEqual(self.result()["audit"]["retries"], 3)

    def test_watermark(self):
        self.assertTrue(self.result(until="2026-04-25T00:00:00Z")["stale"])

    def test_unknown(self):
        self.rows[1]["event"] = "wrong"
        r = self.result()
        self.assertEqual((r["unknown"], r["status"]), (1, "hold"))

    def test_tie(self):
        self.rows[1]["at"] = self.rows[0]["at"]
        self.assertEqual(self.result()["status"], "hold")

    def test_missing(self):
        r = self.result(events=self.config["events"]+["order"], required=["order"])
        self.assertEqual(r["missing"], ["order"])

    def test_naive(self):
        with self.assertRaises(ValueError):
            self.result(until="2026-04-25T00:00:00")
