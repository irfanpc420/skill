import unittest
from scripts import tool as lab


class DecisionTests(unittest.TestCase):
    def test_default(self):
        spec = dict(select=["a"], rename={"a": "b"}, where={}, defaults={"a":1}, rows=[{}, {"a": None}])
        self.assertEqual(lab.run(spec), [{"b":1}, {"b": None}])

    def test_filter_first(self):
        self.assertEqual(lab.run(dict(select=["a"], where={"a":1}, defaults={"a":1}, rows=[{}])), [])
