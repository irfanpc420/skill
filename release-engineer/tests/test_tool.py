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

    def test_shadowed_directories(self):
        for entries in ({"file": b"", "FILE/a": b""}, {"a/b": b"", "a": b""},
                        {"café": b"", "cafe\u0301": b""}):
            with self.assertRaises(ValueError):
                tool.archive(entries)

    def test_windows_names(self):
        for path in ("assets/con.txt", "prn", "AUX/a", "Nul .bin", "a.", "file*"):
            with self.assertRaises(ValueError):
                tool.check(path)

    def test_isolate_artifact_drift(self):
        old = tool.run(self.case)
        self.case["files"]["assets/theme.css"] += "\n"
        new = tool.run(self.case)
        self.assertNotEqual(old["sha256"], new["sha256"])
        self.assertEqual([k for k in old["files"] if old["files"][k] != new["files"][k]],
                         ["assets/theme.css"])
