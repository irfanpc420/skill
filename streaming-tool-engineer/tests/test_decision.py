import json
from pathlib import Path
import unittest
from scripts import tool as lab


class DecisionTests(unittest.TestCase):
    def test_spliced(self):
        case = json.loads(Path("examples/case.json").read_text(encoding="utf-8"))
        s = case["sse"].replace('{"choices"', '{"id":"one","choices"').replace('"one"', '"two"', 1)
        with self.assertRaisesRegex(ValueError, "Mixed"):
            lab.assemble(s)

    def test_consistent(self):
        case = json.loads(Path("examples/case.json").read_text(encoding="utf-8"))
        s = case["sse"].replace('{"choices"', '{"id":"one","choices"')
        self.assertEqual(lab.assemble(s), lab.assemble(case["sse"]))
