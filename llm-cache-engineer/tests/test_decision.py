import unittest
from scripts import tool as lab


class DecisionTests(unittest.TestCase):
    def test_partial(self):
        self.assertEqual(lab.totals([(100, 50), (900, None)])["reuse_bounds"], [.05, .95])

    def test_no_volume(self):
        self.assertIsNone(lab.totals([(0, 0)])["token_coverage"])
        self.assertEqual(lab.totals([(30, None)])["reuse_bounds"], [0, 1])
