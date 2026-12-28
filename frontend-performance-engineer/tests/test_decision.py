import json
from pathlib import Path
import unittest
from scripts import tool as lab


class DecisionTests(unittest.TestCase):
    def test_unknown_size(self):
        case = json.loads(Path("examples/case.json").read_text(encoding="utf-8"))
        r = lab.run(dict(case, max_requests={"image":0, "total":3}))
        self.assertEqual(r["request_budgets"], {"image": "over", "total": "within"})

    def test_bad_limit(self):
        case = json.loads(Path("examples/case.json").read_text(encoding="utf-8"))
        with self.assertRaises(ValueError):
            lab.run(dict(case, max_requests={"total": True}))
