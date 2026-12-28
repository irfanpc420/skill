import json
from pathlib import Path
import unittest
from scripts import profile as lab


class DecisionTests(unittest.TestCase):
    def test_warning_run(self):
        import io
        spec = json.loads(Path("examples/gaming.json").read_text())
        spec["metrics"] = {"battery_pct": [20, 100]}
        data = "sample,metric,value,status\n3,battery_pct,unknown,missing\n2,battery_pct,10,outside\n1,battery_pct,9,outside\n"
        r = lab.summarize(spec, io.StringIO(data), True)["battery_pct"]["episodes"]
        self.assertEqual([x["last"] for x in r], [2, 3])

    def test_healthy(self):
        with open("examples/samples.csv") as stream:
            result = lab.summarize(json.loads(Path("examples/gaming.json").read_text()), stream, True)
        self.assertFalse(result["battery_pct"]["episodes"])
