import unittest
from scripts.web import summary


class PhaseTests(unittest.TestCase):
    def test_ignore_unavailable(self):
        rows = [{"response": {"status": 200}, "timings": {"wait": t}} for t in (-1, 0, 4, 60)]
        phases = summary({"log": {"entries": rows}})["phases"]
        self.assertEqual(phases["wait"], {"known": 3, "p95_ms": 60})
        self.assertIsNone(phases["dns"]["p95_ms"])
