import json
from pathlib import Path
import unittest
from scripts.tool import run


class WorkflowTests(unittest.TestCase):
    def setUp(self):
        self.case = json.loads(Path("examples/case.json").read_text(encoding="utf-8"))

    def codes(self):
        return [x["code"] for x in run(self.case)["issues"]]

    def test_parallel_reverse_completion(self):
        report = run(self.case)
        self.assertTrue(report["valid"])
        self.assertEqual(report["matched_results"], 2)

    def test_truncated(self):
        self.case["messages"] = self.case["messages"][:3]
        self.assertEqual(self.codes(), ["missing_result"])

    def test_duplicate(self):
        self.case["messages"][2]["tool_call_id"] = "a0"
        self.assertEqual(self.codes(), ["duplicate_result", "interrupted_batch"])

    def test_interruption(self):
        self.case["messages"].insert(2, {"role": "user"})
        self.assertEqual(self.codes(), ["interrupted_batch", "late_result", "late_result"])

    def test_bad_object(self):
        f = self.case["messages"][1]["tool_calls"][0]["function"]
        for raw in ('{"a":1,"a":2}', "[]", "NaN", "{"):
            f["arguments"] = raw
            self.assertEqual(self.codes(), ["invalid_arguments"])

    def test_required(self):
        self.case["messages"][1]["tool_calls"][0]["function"]["arguments"] = "{}"
        self.assertEqual(self.codes(), ["missing_required"])

    def test_bad_id_and_tool(self):
        calls = self.case["messages"][1]["tool_calls"]
        calls[0]["function"]["name"] = "unknown"
        calls[1]["id"] = "a0"
        self.assertEqual(self.codes(), ["undeclared_tool", "duplicate_id", "orphan_result"])
