import json
from pathlib import Path
import unittest
from scripts import tool as lab


class DecisionTests(unittest.TestCase):
    def test_short(self):
        r = lab.run(dict(max_cps=5, srt=lab.encode([(0, 500, "abcd"), (600, 900, "a")], False)))
        self.assertEqual(r["reading"][0], dict(cue=1, required_ms=800, extra_ms=300, gap_ms=100))

    def test_rate(self):
        case = json.loads(Path("examples/case.json").read_text(encoding="utf-8"))
        with self.assertRaises(ValueError):
            lab.run(dict(case, max_cps=0))
