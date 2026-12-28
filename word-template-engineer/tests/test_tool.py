import json
from pathlib import Path
import unittest
from scripts import tool


class OfficeTests(unittest.TestCase):
    def setUp(self):
        self.case = json.loads(Path("examples/case.json").read_text(encoding="utf-8"))

    def test_literal(self):
        self.case["values"]["client"] = "A & B <x>"
        doc = tool.Document(tool.BytesIO(tool.build(self.case)[0]))
        self.assertIn("A & B <x>",doc.paragraphs[0].text)

    def test_missing(self):
        del self.case["values"]["client"]
        with self.assertRaises(ValueError):
            tool.build(self.case)

    def test_unused(self):
        self.case["values"]["extra"]="x"
        with self.assertRaises(ValueError):
            tool.build(self.case)

    def test_bad_brace(self):
        with self.assertRaises(ValueError):
            tool.build(dict(self.case,template="{{client }} {{order}}"))

    def test_nested(self):
        self.case["values"]["client"]="{{other}}"
        with self.assertRaises(ValueError):
            tool.build(self.case)

    def test_privacy(self):
        self.assertEqual(tool.build(self.case)[1],dict(fields=2,count=2))
