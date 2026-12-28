import unittest
from scripts import tool as lab


class DecisionTests(unittest.TestCase):
    def test_owner(self):
        r = lab.run({"html": '<div id="x" aria-owns="x x"></div>'})
        self.assertEqual(len(r["issues"]), 2)

    def test_active(self):
        r = lab.run({"html": '<div aria-activedescendant="a b" aria-flowto="c"></div>'})
        self.assertIn("multiple_active_descendants", [i["rule"] for i in r["issues"]])
        self.assertEqual(r["references"], 3)
