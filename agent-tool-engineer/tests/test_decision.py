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

    def test_nested_constraints(self):
        for value, schema in [(True, {"enum":[1]}), ([1], {"const":[True]}),
                              ({"n":5}, {"properties":{"n":{"exclusiveMaximum":5}}}),
                              ([""], {"items":{"minLength":1}}), ([1],{"minItems":2})]:
            self.assertFalse(lab.conforms(value,schema))
        self.assertTrue(lab.conforms(3,{"minimum":3,"const":3}))
        self.assertTrue(lab.conforms("🙂",{"maxLength":1}))

    def test_unknown_reference(self):
        with self.assertRaises(ValueError):
            lab.conforms({}, {"$ref":"#/defs/body"})
