import json
from pathlib import Path
import unittest
from scripts import tool as lab


class DecisionTests(unittest.TestCase):
    def test_stable(self):
        case = json.loads(Path("examples/case.json").read_text(encoding="utf-8"))
        root = Path("examples")
        old = lab.run(case, root)
        new = lab.run(dict(case, previous_hashes=old["hashes"]), root)
        self.assertEqual(new["delta"]["changed_bytes"], 0)
        self.assertEqual(new["version"], old["version"])

    def test_removed(self):
        case = json.loads(Path("examples/case.json").read_text(encoding="utf-8"))
        r = lab.run(dict(case, previous_hashes={"old.js": "0"*64}), Path("examples"))
        self.assertEqual(r["delta"]["removed"], ["old.js"])
