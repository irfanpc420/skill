import json
from pathlib import Path
import unittest
from scripts import tool as lab


class DecisionTests(unittest.TestCase):
    def test_triples(self):
        case = json.loads(Path("examples/case.json").read_text(encoding="utf-8"))
        from itertools import product, combinations
        r = lab.run(dict(case, strength=3))
        def triples(rows):
            return {t for row in rows for t in combinations(row.items(), 3)}
        rows = [dict(zip(case["axes"], v)) for v in product(*case["axes"].values())]
        valid = [row for row in rows if not any(e.items() <= row.items() for e in case["exclude"])]
        self.assertEqual(triples(r["cases"]), triples(valid))

    def test_invalid(self):
        case = json.loads(Path("examples/case.json").read_text(encoding="utf-8"))
        with self.assertRaises(ValueError):
            lab.run(dict(case, strength=4))
