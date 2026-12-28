import unittest
from scripts import tool as lab


class DecisionTests(unittest.TestCase):
    def test_exact(self):
        r = lab.run(dict(target=.99, limit_ms=10, events=[["x", 20, 500]]))
        self.assertEqual(r["total"]["clean_requests_needed"], 99)

    def test_met(self):
        r = lab.run(dict(target=.5, limit_ms=10, events=[["x", 20, 500], ["x", 10, 200]]))
        self.assertEqual(r["total"]["clean_requests_needed"], 0)
