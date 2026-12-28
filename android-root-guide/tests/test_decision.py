import json
from pathlib import Path
import unittest
from scripts import preflight as lab


class DecisionTests(unittest.TestCase):
    def test_custom_key(self):
        a = json.loads(Path("examples/adb.json").read_text())
        a["ro.boot.verifiedbootstate"] = "yellow"
        r = lab.compare_modes(a, json.loads(Path("examples/fastboot.json").read_text()))
        self.assertEqual(r["review"], ["custom_trust_root"])
        self.assertEqual(r["result"], "hold")

    def test_locked_orange(self):
        a = json.loads(Path("examples/adb.json").read_text())
        a["ro.boot.verifiedbootstate"] = "orange"
        self.assertEqual(lab.compare_modes(a, json.loads(Path("examples/fastboot.json").read_text()))["result"], "hold")
