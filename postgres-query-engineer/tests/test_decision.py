import unittest
from scripts import tool as lab


class DecisionTests(unittest.TestCase):
    def test_loop(self):
        n = {"Node Type": "Seq Scan", "Actual Loops":4, "Actual Rows":3, "Shared Hit Blocks":9, "Shared Read Blocks":1}
        r = lab.run({"plan": [{"Plan": n}]})["nodes"][0]
        self.assertEqual((r["rows_across_loops"], r["shared_hit_fraction"], r["shared_reads"]), (12, .9, 1))

    def test_unknown(self):
        self.assertIsNone(lab.run({"plan": [{"Plan": {"Node Type": "Result"}}]})["nodes"][0]["shared_hit_fraction"])
