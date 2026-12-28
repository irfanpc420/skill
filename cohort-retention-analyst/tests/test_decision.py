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

    def test_maturity(self):
        rows = self.result()["summary"]
        self.assertEqual([(r["returned"], r["eligible"]) for r in rows],
                         [(72, 96), (50, 88), (19, 56), (0, 0)])
        self.assertIsNone(rows[-1]["rate"])

    def test_unique_return(self):
        row = next(r for r in self.rows if r["event"] == "edit")
        before = self.result()["cohorts"]
        self.rows.append(dict(row, id="extra"))
        self.assertEqual(self.result()["cohorts"], before)

    def test_utc_date(self):
        self.rows = [dict(user="a", id="1", event="signup", at="2026-04-02T01:59:00+02:00"),
                     dict(user="a", id="2", event="edit", at="2026-04-02T00:00:00Z")]
        self.assertEqual(self.result()["cohorts"][0]["returned"][0], 1)
        mid = self.result(until="2026-04-02T23:59:59Z")
        self.assertIsNone(mid["cohorts"][0]["returned"][0])

    def test_weighting(self):
        # One return among three members across two unequal cohorts.
        self.rows = [dict(id=str(i), user=u, event=e, at=f"2026-04-0{d}T01:00:00Z")
                     for i, (u,e,d) in enumerate([("a","signup",1), ("a","edit",2),
                                                   ("b","signup",2), ("c","signup",2)])]
        self.assertEqual(self.result()["summary"][0]["rate"], 1/3)

    def test_absent(self):
        self.assertEqual(self.result(entry="other")["no_entry"], 121)

    def test_bad_days(self):
        for days in ([0], [True], [2,1], [3,3], []):
            with self.assertRaises(ValueError):
                self.result(days=days)
