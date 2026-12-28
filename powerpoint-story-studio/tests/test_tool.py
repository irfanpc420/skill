import json
from pathlib import Path
import unittest
from scripts import tool


class OfficeTests(unittest.TestCase):
    def setUp(self):
        self.case = json.loads(Path("examples/case.json").read_text(encoding="utf-8"))

    def test_decision(self):
        raw,summary = tool.build(self.case)
        deck = tool.Presentation(tool.BytesIO(raw))
        self.assertEqual(summary["variance"],-2025)
        self.assertIn(self.case["decision"],deck.slides[-1].notes_slide.notes_text_frame.text)

    def test_native_table(self):
        deck = tool.Presentation(tool.BytesIO(tool.build(self.case)[0]))
        t, = [s.table for s in deck.slides[2].shapes if s.has_table]
        self.assertEqual(t.cell(1,3).text,"-1,200")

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
