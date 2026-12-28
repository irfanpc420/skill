import json
from pathlib import Path
import unittest
from scripts import tool


class OfficeTests(unittest.TestCase):
    def setUp(self):
        self.case = json.loads(Path("examples/case.json").read_text(encoding="utf-8"))

    def test_editable(self):
        deck = tool.Presentation(tool.BytesIO(tool.build(self.case)[0]))
        chart, = [s.chart for s in deck.slides[1].shapes if s.has_chart]
        self.assertEqual(len(chart.series),2)
        self.assertEqual(sum(chart.series[0].values),4350)
        self.assertEqual(sum(chart.series[1].values),6375)

    def test_pagination(self):
        self.case["periods"].append(dict(label="Jul",forecast=5,plan=6))
        deck = tool.Presentation(tool.BytesIO(tool.build(self.case)[0]))
        self.assertEqual(len(deck.slides),5)
        self.assertTrue(all(s.has_notes_slide for s in deck.slides))
