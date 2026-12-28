import json
from pathlib import Path
import unittest
from scripts import tool


class WorkflowTests(unittest.TestCase):
    def setUp(self):
        self.case = json.loads(Path("examples/case.json").read_text(encoding="utf-8"))

    def test_interleaved_fragments(self):
        calls = tool.assemble(self.case["sse"])[0]["tool_calls"]
        self.assertEqual([c["function"]["name"] for c in calls], ["lookup", "lookup"])
        self.assertEqual(json.loads(calls[0]["function"]["arguments"])["city"], "Dhaka")

    def test_private_summary(self):
        self.assertNotIn("Dhaka", str(tool.run(self.case)))

    def test_line_endings(self):
        raw = ": heartbeat\r\n\r\n"+self.case["sse"].replace("\n", "\r\n")
        self.assertEqual(tool.assemble(raw), tool.assemble(self.case["sse"]))

    def test_truncation(self):
        raw = self.case["sse"]
        for bad in (raw.split("[DONE]")[0], raw.replace('"finish_reason":"tool_calls"',
                                                           '"finish_reason":"length"'), raw+raw):
            with self.assertRaises(ValueError):
                tool.assemble(bad)

    def test_reused_id(self):
        with self.assertRaises(ValueError):
            tool.assemble(self.case["sse"].replace("call_1", "call_0"))

    def test_invalid_numbers_and_duplicates(self):
        for text in ('{"a":1,"a":2}', '{"v":NaN}'):
            with self.assertRaises(ValueError):
                tool.strict(text)

    def test_late_fragment(self):
        stream = self.case["sse"]
        with self.assertRaises(ValueError):
            tool.assemble(stream.replace("data: [DONE]", stream.split("\n")[0]+"\n\ndata: [DONE]"))
