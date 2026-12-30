import unittest
from scripts import tool as lab


class DecisionTests(unittest.TestCase):
    def test_partial(self):
        self.assertEqual(lab.totals([(100, 50), (900, None)])["reuse_bounds"], [.05, .95])

    def test_no_volume(self):
        self.assertIsNone(lab.totals([(0, 0)])["token_coverage"])
        self.assertEqual(lab.totals([(30, None)])["reuse_bounds"], [0, 1])

    def test_orion(self):
        from pathlib import Path
        lines = Path("examples/turns.log").read_text().splitlines()
        total = lab.run(lab.orion_log(lines))["total"]
        self.assertEqual(total["reuse_fraction"], .8)
        self.assertEqual(total["unknown_prompt_tokens"], 10000)
        self.assertEqual(total["measured_prompt_tokens"], 1000)
        self.assertIsNone(lab.run(lab.orion_log(lines[1:]))["total"]["reuse_fraction"])
        for suffix in (" cache_prompt=400", " prompt=100", " cache_reported=0"):
            with self.assertRaises(ValueError):
                lab.orion_log([lines[0]+suffix])

    def test_overclaimed(self):
        with self.assertRaises(ValueError):
            lab.run({"usage":{"prompt_tokens":100,"covered_prompt_tokens":10,
                              "prompt_tokens_details":{"cached_tokens":11}}})
