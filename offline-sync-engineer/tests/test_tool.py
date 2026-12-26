import json
from pathlib import Path
import unittest

from scripts import tool


class WorkflowTests(unittest.TestCase):
    def setUp(self):
        self.case = json.loads(Path("examples/case.json").read_text(encoding="utf-8"))

    def test_overlap_blocks_commit(self):
        result = tool.run(self.case)
        self.assertEqual(result["conflicts"][0]["path"], "/title")
        self.assertIsNone(result["merged"])

    def test_independent(self):
        self.case["remote"]["title"] = "Draft"
        merged = tool.run(self.case)["merged"]
        self.assertEqual(merged, {"title": "Review", "tags": ["team"], "info": {"rank": 2}})

    def test_tombstone(self):
        result = tool.run(dict(base={"a/b~": 1}, local={}, remote={"a/b~": None}))
        self.assertEqual(result["conflicts"], [{"path": "/a~1b~0", "kind": "delete_vs_edit"}])

    def test_two_identical_deletes(self):
        self.assertEqual(tool.run(dict(base={"x": 1}, local={}, remote={}))["merged"], {})

    def test_arrays_are_atomic(self):
        self.assertIsNone(tool.run(dict(base={"x": []}, local={"x": [True]},
                                        remote={"x": [1]}))["merged"])

    def test_merge_symmetry_and_retry(self):
        self.case["remote"]["title"] = "Draft"
        merged = tool.run(self.case)["merged"]
        swapped = dict(self.case, local=self.case["remote"], remote=self.case["local"])
        self.assertEqual(merged, tool.run(swapped)["merged"])
        self.assertEqual(merged, tool.run(dict(self.case, remote=merged))["merged"])
        self.assertEqual(merged, {"title": "Review", "info": {"rank": 2}, "tags": ["team"]})
