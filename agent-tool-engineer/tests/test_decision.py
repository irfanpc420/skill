import json
from pathlib import Path
import unittest
from scripts import tool as lab


class DecisionTests(unittest.TestCase):
    def test_nested_type(self):
        self.assertFalse(lab.conforms([True], {"items": {"type": "integer"}}))
        self.assertTrue(lab.conforms([None, 2], {"items": {"type": ["integer", "null"]}}))

    def test_closed(self):
        self.assertFalse(lab.conforms({"other": "1"}, {"additionalProperties": {"type": "integer"}}))
        case = json.loads(Path("examples/case.json").read_text(encoding="utf-8"))
        case["tools"][0]["function"]["parameters"]["additionalProperties"] = False
        case["messages"][1]["tool_calls"][0]["function"]["arguments"] = '{"city":"x","extra":2}'
        self.assertEqual(lab.run(case)["issues"][0]["code"], "argument_schema")
