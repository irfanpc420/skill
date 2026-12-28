import unittest
from scripts import tool as lab


class DecisionTests(unittest.TestCase):
    def test_ambiguous(self):
        self.assertEqual(lab.run({"policies": ["uncertain"]})["unverified_points"]["uncertain"], ["sent", "committed"])

    def test_duplicate_risk(self):
        self.assertEqual(lab.run({"policies": ["blind_retry", "idempotent"]})["verified_policies"], ["idempotent"])
