import unittest
from scripts.frame_budget import analyze


class BudgetTests(unittest.TestCase):
    def test_hitches(self):
        report = analyze([16, 16, 18, 40, 80], 30)
        self.assertEqual(report["over_budget"], 2)
        self.assertEqual(report["above_double_budget"], 1)
        self.assertEqual(report["p50_ms"], 18)
        self.assertEqual(report["effective_fps"], 29.41)

    def test_exact_budget(self):
        self.assertEqual(analyze([20], 50)["over_budget"], 0)

    def test_invalid(self):
        for sample in ([], [0], [-1], [float("nan")]):
            with self.assertRaises(ValueError):
                analyze(sample, 60)

    def test_cluster_location(self):
        report = analyze([25, 20, 40, 21, 20], 50)
        self.assertEqual((report["longest_streak"], report["first_frame_of_streak"]), (2, 3))
        self.assertEqual(report["excess_ms"], 26)

    def test_no_streak(self):
        self.assertIsNone(analyze(iter([20, 19]), 50)["first_frame_of_streak"])

    def test_different_capture_lengths(self):
        from scripts.frame_budget import report
        import tempfile
        from pathlib import Path
        with tempfile.TemporaryDirectory() as tmp:
            case = Path(tmp) / "current.csv"
            case.write_text("frame_ms\n40\n25\n", encoding="utf-8")
            stats = report(case, 30, "examples/frames.csv")
            self.assertEqual(stats["worst_frame"], 1)
            self.assertAlmostEqual(stats["delta"]["over_budget_fraction"], .1)
            self.assertEqual(stats["delta"]["worst_ms"], -40)
