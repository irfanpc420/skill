import unittest
from scripts import frame_budget as lab


class DecisionTests(unittest.TestCase):
    def test_tail(self):
        self.assertEqual(lab.analyze([10]*198+[40, 60], 60)["slowest_percent_fps"], 20)

    def test_small(self):
        self.assertEqual(lab.analyze([10, 11], 60)["slow_sample_count"], 1)
