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

    def test_reference(self):
        r = self.result()
        self.assertEqual(r["decision"], "above_threshold")
        self.assertAlmostEqual(r["interval_pp"][0], 5.51407733)
        self.assertAlmostEqual(r["interval_pp"][1], 24.11349309)
        self.assertEqual(r["ratio_p"], 1)

    def test_preplanned_threshold(self):
        self.assertEqual(self.result(min_lift_pp=10)["decision"], "inconclusive")
        self.assertEqual(self.result(min_lift_pp=25)["decision"], "below_threshold")

    def test_reversal(self):
        for row in self.rows:
            row["arm"] = "treatment" if row["arm"] == "control" else "control"
        self.assertEqual(self.result()["decision"], "harm")

    def test_duplicate_assignment(self):
        self.rows[-1]["unit"] = self.rows[0]["unit"]
        with self.assertRaises(ValueError):
            self.result()

    def test_sparse(self):
        for row in self.rows[:200]:
            row["converted"] = "0"
        self.assertIn("sparse_cells", self.result()["reasons"])
        self.assertIsNone(self.result()["interval_pp"])

    def test_mismatch(self):
        r = self.result(treatment_share=0.7)
        self.assertIn("allocation_mismatch", r["reasons"])
        self.assertIsNone(r["lift_pp"])

    def test_early_or_late(self):
        for target in (399, 401):
            self.assertEqual(self.result(planned_n=target)["decision"], "hold")

    def test_missing_arm(self):
        self.rows = self.rows[:200]
        self.assertIsNone(self.result()["arms"]["treatment"]["rate"])
