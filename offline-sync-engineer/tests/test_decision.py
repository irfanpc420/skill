import json
from pathlib import Path
import unittest
from scripts import tool as lab


class DecisionTests(unittest.TestCase):
    def test_tombstone(self):
        r = lab.run(dict(base={"a/b":1}, local={}, remote={"a/b":2}, resolutions={"/a~1b": "local"}))
        self.assertEqual(r["merged"], {})

    def test_stale(self):
        case = json.loads(Path("examples/case.json").read_text(encoding="utf-8"))
        with self.assertRaises(ValueError):
            lab.run(dict(case, resolutions={"/info": "remote"}))
