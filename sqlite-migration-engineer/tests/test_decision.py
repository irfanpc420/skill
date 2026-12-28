import json
from pathlib import Path
import unittest
from scripts import tool as lab


class DecisionTests(unittest.TestCase):
    def test_duplicate(self):
        case = json.loads(Path("examples/case.json").read_text(encoding="utf-8"))
        r = lab.run(dict(case, reject_probes=[["INSERT INTO notes(id) VALUES(?)", [1]]]))
        self.assertEqual(r["rejections_per_run"], 1)

    def test_valid_write(self):
        case = json.loads(Path("examples/case.json").read_text(encoding="utf-8"))
        with self.assertRaisesRegex(ValueError, "immediate"):
            lab.run(dict(case, reject_probes=[["INSERT INTO notes(id) VALUES(?)", [2]]]))
