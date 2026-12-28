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

    def test_retention(self):
        r = self.result()
        self.assertEqual(r["grr"], 4760/5400)
        self.assertEqual(r["nrr"], 5160/5400)
        self.assertEqual(sum(m["delta_cents"] for m in r["movements"].values()), 66000)

    def test_history(self):
        self.rows[0]["paid_before"] = "1"
        r = self.result()
        self.assertEqual(r["movements"]["reactivation"]["delta_cents"], 90000)
        self.assertEqual(r["nrr"], 5160/5400)

    def test_currency(self):
        self.rows[0]["currency"] = "EUR"
        with self.assertRaises(ValueError):
            self.result()

    def test_no_opening(self):
        self.rows = self.rows[:2]
        r = self.result(expected_accounts=2, expected_opening="0.00", expected_closing="900.00")
        self.assertIsNone(r["nrr"])
        self.assertIsNone(r["grr"])

    def test_duplicate_even_if_flat(self):
        self.rows[-1]["account"] = self.rows[0]["account"]
        with self.assertRaises(ValueError):
            self.result()

    def test_unbalanced(self):
        with self.assertRaises(ValueError):
            self.result(expected_closing="6060.01")

    def test_amounts(self):
        self.assertEqual(tool.cents("9999999999999.99"), 999999999999999)
        for amount in ("-5.00", "1.001", "1e4", 1, "2", "2,000.00"):
            with self.assertRaises(ValueError):
                tool.cents(amount)
