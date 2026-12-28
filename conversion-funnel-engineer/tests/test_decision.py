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

    def path_for(self, events):
        self.rows = [dict(id=str(i), user="a", at="2026-04-"+time+":00Z", event=name)
                     for i, (time, name) in enumerate(events)]

    def test_denominator(self):
        r = self.result()
        self.assertEqual([s["reached"] for s in r["stages"]], [120, 96, 64, 44])
        self.assertEqual(r["pending"], 1)
        self.assertEqual(r["completion_seconds"]["50"], 5940)

    def test_exclusive(self):
        self.path_for([("01T00:00", "visit"), ("03T00:00", "signup")])
        self.assertEqual(self.result()["stages"][1]["reached"], 0)

    def test_pending(self):
        self.path_for([("14T00:00", "visit"), ("14T01:00", "signup")])
        self.assertIsNone(self.result()["stages"][0]["rate"])
        self.assertEqual(self.result(window_hours=24)["stages"][1]["reached"], 1)

    def test_no_restart(self):
        self.path_for([("01T00:00", "visit"), ("04T00:00", "visit"), ("04T01:00", "signup")])
        self.assertEqual(self.result()["stages"][1]["reached"], 0)

    def test_tie_cannot_advance(self):
        self.path_for([("01T00:00", "visit"), ("01T00:00", "signup")])
        self.assertEqual(self.result()["stages"][1]["reached"], 0)

    def test_skip_early_step(self):
        self.path_for([("01T00:00", "visit"), ("01T01:00", "activate"), ("01T02:00", "signup")])
        self.assertEqual(self.result()["stages"][2]["reached"], 0)

    def test_steps(self):
        with self.assertRaises(ValueError):
            self.result(steps=["visit"]*2)

    def test_short_window(self):
        stages = self.result(window_hours=1)["stages"]
        self.assertEqual([s["reached"] for s in stages], [121, 96, 64, 7])
