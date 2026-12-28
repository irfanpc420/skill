import json
from pathlib import Path
import unittest
from scripts import tool


class OfficeTests(unittest.TestCase):
    def setUp(self):
        self.case = json.loads(Path("examples/case.json").read_text(encoding="utf-8"))

    def test_columns(self):
        self.assertEqual(tool.preflight(self.case,Path("examples"))["per_file"],[1,1])

    def test_collision(self):
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            for file in self.case["files"]:
                (Path(tmp)/file).write_bytes(Path("examples/north.csv").read_bytes())
            with self.assertRaisesRegex(ValueError,"Duplicate"):
                tool.preflight(self.case,Path(tmp))
