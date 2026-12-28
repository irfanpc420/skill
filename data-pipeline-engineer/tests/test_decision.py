import unittest
from scripts import tool as lab


class DecisionTests(unittest.TestCase):
    def test_decimal(self):
        r = lab.run(dict(schema={"n": "decimal"}, key=["n"], csv="n\n0.1\n0.2\n0.10\n"))
        self.assertEqual(r["accepted_totals"]["n"], "0.3")

    def test_precision(self):
        n = "9"*40
        r = lab.run(dict(schema={"n": "decimal"}, key=["n"], csv="n\n"+n+"\n0.1\n"))
        self.assertEqual(r["accepted_totals"]["n"], n+".1")
