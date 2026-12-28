import json
from pathlib import Path
import unittest
from scripts import tool


class OfficeTests(unittest.TestCase):
    def setUp(self):
        self.case = json.loads(Path("examples/case.json").read_text(encoding="utf-8"))

    def test_split(self):
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            file = Path(tmp)/"split.docx"
            d = tool.Document()
            p = d.add_paragraph()
            p.add_run("{{cl").bold = True
            p.add_run("ient}}!")
            d.add_table(1,1).cell(0,0).text = "{{order}}"
            d.sections[0].header.paragraphs[0].text = "{{client}}"
            d.save(file)
            raw,summary = tool.build(self.case,file)
            result = tool.Document(tool.BytesIO(raw))
            self.assertEqual(summary["count"],3)
            self.assertEqual(result.paragraphs[0].text,"Nora!")
            self.assertTrue(result.paragraphs[0].runs[0].bold)
            self.assertEqual(result.tables[0].cell(0,0).text,"0007")
            self.assertEqual(result.sections[0].header.paragraphs[0].text,"Nora")

    def test_adjacent(self):
        self.case["template"] = "{{client}}{{order}}{{client}}"
        raw,_ = tool.build(self.case)
        self.assertEqual(tool.Document(tool.BytesIO(raw)).paragraphs[0].text,"Nora0007Nora")
