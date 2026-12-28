import json
from pathlib import Path
import unittest
from scripts import tool


class WorkflowTests(unittest.TestCase):
    def setUp(self):
        self.case = json.loads(Path("examples/case.json").read_text(encoding="utf-8"))

    def test_handshake(self):
        result = tool.run(self.case)
        self.assertEqual([r["id"] for r in result["replies"]], [1, 2, 3])
        counts = json.loads(result["replies"][-1]["result"]["content"][0]["text"])
        self.assertEqual(counts, {"codepoints": 4, "utf8_bytes": 5})

    def test_wait_for_initialized(self):
        self.case["requests"].pop(1)
        self.assertEqual(tool.run(self.case)["replies"][1]["error"]["code"], -32002)

    def test_repeated_initialize(self):
        server = tool.Server()
        req = self.case["requests"][0]
        server.reply(req)
        self.assertEqual(server.reply(req)["error"]["code"], -32600)

    def test_invalid_arguments(self):
        self.case["requests"][-1]["params"]["arguments"]["extra"] = 2
        self.assertEqual(tool.run(self.case)["replies"][-1]["error"]["code"], -32602)

    def test_method(self):
        self.case["requests"][-1]["method"] = "unknown"
        self.assertEqual(tool.run(self.case)["replies"][-1]["error"]["code"], -32601)

    def test_tool_error(self):
        self.case["requests"][-1]["params"]["arguments"]["text"] = "x"*10001
        self.assertTrue(tool.run(self.case)["replies"][-1]["result"]["isError"])

    def test_stdio(self):
        import subprocess
        import sys
        lines = ["{"]+[json.dumps(req) for req in self.case["requests"]]
        result = subprocess.run([sys.executable, "-B", "scripts/tool.py", "--stdio"],
                                input="\n".join(lines)+"\n", capture_output=True, text=True,
                                check=True, timeout=8)
        first, *replies = [json.loads(line) for line in result.stdout.splitlines()]
        self.assertEqual(first["error"]["code"], -32700)
        self.assertEqual(replies, tool.run(self.case)["replies"])
