import json
from pathlib import Path
import unittest
from scripts.tool import run


class WorkflowTests(unittest.TestCase):
    def setUp(self):
        self.case = json.loads(Path("examples/case.json").read_text(encoding="utf-8"))

    def test_token_weighted(self):
        result = run(self.case)
        self.assertEqual(result["total"]["reuse_fraction"], 1600/4400)
        self.assertEqual(result["total"]["unknown_requests"], 1)
        self.assertEqual(result["changes"], [{"response": 3, "changed": ["model", "provider", "prefix"]}])
        self.assertEqual(len(result["routes"]), 2)

    def test_single_raw_response(self):
        self.assertEqual(run(self.case["responses"][0])["total"]["reuse_fraction"], 0)

    def test_absent_usage_detail(self):
        self.assertIsNone(run(self.case["responses"][2])["total"]["reuse_fraction"])

    def test_no_content_echo(self):
        self.assertNotIn("private", str(run(dict(self.case["responses"][0], choices=["private"]))))

    def test_separate_sessions(self):
        self.case["responses"][2]["session"] = "other"
        self.assertFalse(run(self.case)["changes"])

    def test_impossible_count(self):
        for count in (-1, True, 0.3, 2001):
            row = self.case["responses"][0]
            row["usage"]["prompt_tokens_details"]["cached_tokens"] = count
            with self.assertRaises(ValueError):
                run(row)
