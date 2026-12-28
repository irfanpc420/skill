import unittest
from scripts import web as lab


class DecisionTests(unittest.TestCase):
    def test_timed(self):
        r = lab.summary({"log": {"entries": [{"time":7, "response": {"status":200, "content": {"mimeType": "text/css"}}}]}})
        self.assertEqual(r["timing_by_type"]["style"]["p95_ms"], 7)

    def test_absent(self):
        r = lab.summary({"log": {"entries": [{"response": {"status":200}}]}})
        self.assertIsNone(r["timing_by_type"]["other"]["p95_ms"])
