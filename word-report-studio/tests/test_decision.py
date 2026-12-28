import json
from pathlib import Path
import unittest
from scripts import tool


class OfficeTests(unittest.TestCase):
    def setUp(self):
        self.case = json.loads(Path("examples/case.json").read_text(encoding="utf-8"))

    def test_total(self):
        doc = tool.Document(tool.BytesIO(tool.build(self.case)[0]))
        self.assertEqual([c.text for c in doc.tables[0].rows[-1].cells],["Total","4,350","6,375","-2,025"])

    def test_long(self):
        self.case["periods"].append(dict(label="Jul",forecast=2,plan=4))
        doc = tool.Document(tool.BytesIO(tool.build(self.case)[0]))
        self.assertIn('w:type="page"',doc._element.xml)
        self.assertEqual(len(doc.tables[1].rows),9)
