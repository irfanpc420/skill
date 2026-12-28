import json
from pathlib import Path
import unittest
from scripts import tool


class WorkflowTests(unittest.TestCase):
    def setUp(self):
        self.case = json.loads(Path("examples/case.json").read_text(encoding="utf-8"))

    def test_hidden_regression(self):
        result = tool.run(self.case)
        self.assertEqual(result["overall"]["before"], result["overall"]["after"])
        self.assertEqual(result["regressions"], ["cancel"])
        self.assertEqual(result["groups"]["paraphrase"]["after"]["recall"], 1)

    def test_grading(self):
        self.assertLess(tool.metrics(["a", "b"], {"a": 1, "b": 3}, 2)["ndcg"], 1)

    def test_empty_retrieval(self):
        self.assertEqual(tool.metrics([], {"a": 3}, 5)["reciprocal_rank"], 0)

    def test_invalid_judgments(self):
        for grades in ({"missing": 1}, {"b": 4}, {"a": 0}):
            self.case["queries"][0]["grades"] = grades
            with self.assertRaises(ValueError):
                tool.run(self.case)

    def test_repeated_semantic_id(self):
        self.case["queries"][0]["semantic"] = ["d", "d"]
        with self.assertRaises(ValueError):
            tool.run(self.case)

    def test_reproducible(self):
        flipped = dict(reversed(list(self.case["documents"].items())))
        self.assertEqual(tool.run(self.case), tool.run(dict(self.case, documents=flipped)))

    def test_depth(self):
        second = tool.run(dict(self.case, k=2))["groups"]["action"]["after"]
        self.assertEqual(second["recall"], 1)
        self.assertEqual(second["reciprocal_rank"], .5)
