import json
from pathlib import Path
import unittest

from scripts import tool


class WorkflowTests(unittest.TestCase):
    def setUp(self):
        self.case = json.loads(Path("examples/case.json").read_text(encoding="utf-8"))

    def test_order(self):
        files = {"a":b"one","b":b"two"}
        self.assertEqual(tool.archive(files), tool.archive(dict(reversed(list(files.items())))))

    def test_paths(self):
        for name in ("../x","/tmp","C:/x","a//x"):
            with self.assertRaises(ValueError):
                tool.archive({name:b"a"})

    def test_case_collision(self):
        with self.assertRaises(ValueError):
            tool.archive({"A":b"x","a":b"y"})
