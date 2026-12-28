import json
from pathlib import Path
import unittest
from scripts import tool as lab


class DecisionTests(unittest.TestCase):
    def test_parity(self):
        case = json.loads(Path("examples/case.json").read_text(encoding="utf-8"))
        r = lab.run(case)["replies"][-1]["result"]
        self.assertEqual(r["structuredContent"], json.loads(r["content"][0]["text"]))
        self.assertEqual(r["structuredContent"]["utf8_bytes"], 5)

    def test_limit(self):
        case = json.loads(Path("examples/case.json").read_text(encoding="utf-8"))
        case["requests"][-1]["params"]["arguments"]["text"] = "a"*10001
        self.assertNotIn("structuredContent", lab.run(case)["replies"][-1]["result"])
