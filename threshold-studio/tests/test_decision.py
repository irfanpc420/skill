import unittest
from scripts import tool as lab


class DecisionTests(unittest.TestCase):
    def test_cycle(self):
        r = lab.shortcuts([dict(id="a", paths=["b"]), dict(id="b", paths=["a"]), dict(id="c")])
        self.assertEqual(r["outside_shortcuts"], ["c"])

    def test_shortest(self):
        r = lab.shortcuts([dict(id="a", paths=["b", "c"]), dict(id="b", paths=["c"]), dict(id="c")])
        self.assertEqual(r["routes"]["c"], ["a", "c"])
