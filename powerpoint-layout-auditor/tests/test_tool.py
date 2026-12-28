import json
from pathlib import Path
import unittest
from scripts import tool


class OfficeTests(unittest.TestCase):
    def setUp(self):
        self.case = json.loads(Path("examples/case.json").read_text(encoding="utf-8"))

    def test_bounds(self):
        r = tool.scan(self.case)
        self.assertEqual([i["objects"] for i in r["findings"] if i["issue"]=="outside"],[["Footer"]])

    def test_small(self):
        self.assertEqual(tool.scan(self.case)["findings"][0]["issue"],"small_type")

    def test_tolerance(self):
        self.assertFalse(tool.analyze(1,[["x",-.001,0,1,1,15]],1,1,14))

    def test_negative(self):
        with self.assertRaises(ValueError):
            tool.analyze(1,[["x",1,1,-1,1,13]],1,1,14)

    def test_threshold(self):
        with self.assertRaises(ValueError):
            tool.scan(dict(self.case,min_pt=False))

    def test_real_slide(self):
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            file = Path(tmp)/"sample.pptx"
            d = tool.Presentation()
            s = d.slides.add_slide(d.slide_layouts[6])
            s.shapes.add_textbox(0,0,d.slide_width*2,d.slide_height).text = "Outside"
            d.save(file)
            r = tool.scan(self.case,file)
            self.assertEqual(r["missing_notes"],[1])
            self.assertEqual(r["findings"][0]["issue"],"outside")
