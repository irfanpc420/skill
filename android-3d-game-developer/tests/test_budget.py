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
