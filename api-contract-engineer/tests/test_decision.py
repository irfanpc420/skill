import json
from pathlib import Path
import unittest
from scripts import tool as lab


class DecisionTests(unittest.TestCase):
    def test_weaker_output(self):
        case = json.loads(Path("examples/case.json").read_text(encoding="utf-8"))
        for side, keys in (("before", ["id"]), ("after", [])):
            r = case[side]["paths"]["/orders"]["post"]["responses"]["201"]
            r["content"] = {"application/json": {"schema": {"type": "object", "required": keys}}}
        self.assertIn(["break", "POST /orders", "response guarantee lost: 201 id"], lab.run(case)["findings"])

    def test_media(self):
        case = json.loads(Path("examples/case.json").read_text(encoding="utf-8"))
        case["before"]["paths"]["/orders"]["post"]["responses"]["201"]["content"] = {"text/plain": {}}
        self.assertIn(["review", "POST /orders", "response media missing: 201 text/plain"], lab.run(case)["findings"])
