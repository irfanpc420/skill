import json
from pathlib import Path
import unittest
from scripts import tool


class OfficeTests(unittest.TestCase):
    def setUp(self):
        self.case = json.loads(Path("examples/case.json").read_text(encoding="utf-8"))

    def test_print(self):
        doc = tool.Document(tool.BytesIO(tool.build(self.case)[0]))
        self.assertIn("NUMPAGES",doc.sections[0].footer._element.xml)
        self.assertIn("tblHeader",doc.tables[0]._tbl.xml)

    def test_structure(self):
        doc = tool.Document(tool.BytesIO(tool.build(self.case)[0]))
        self.assertEqual(len([p for p in doc.paragraphs if p.style.name=="Heading 1"]),3)
        self.assertEqual(doc.tables[1].cell(1,1).text,"Sales lead")

    def test_stale(self):
        with self.assertRaisesRegex(ValueError,"Refresh"):
            tool.prepare(self.case,dict(self.case,scenario="Changed"))

    def test_invalid_date(self):
        self.case["actions"][0]["due"]="2026-02-29"
        with self.assertRaises(ValueError):
            tool.prepare(self.case)

    def test_headline(self):
        self.assertIn("matches plan",tool.headline(self.case,dict(variance=0)))
        self.assertIn("above plan",tool.headline(self.case,dict(variance=100)))

    def test_bad_number(self):
        self.case["periods"][0]["forecast"]=True
        with self.assertRaises(ValueError):
            tool.prepare(self.case)
