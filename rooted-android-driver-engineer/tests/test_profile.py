import json
import subprocess
import tempfile
import unittest
from pathlib import Path
from scripts.profile import render, SOURCES


class ProfileTests(unittest.TestCase):
    def setUp(self):
        self.spec = json.loads(Path("examples/gaming.json").read_text())
        self.spec["samples"] = 1

    def test_generated_script(self):
        with tempfile.TemporaryDirectory() as tmp:
            props, script = render(self.spec)
            values = {"battery_pct": "3", "battery_deci_c": "-10",
                      "available_kib": "MemAvailable:  1000000 kB", "current_ua": "-4200000"}
            for key in self.spec["metrics"]:
                node = Path(tmp) / key
                if key in values:
                    node.write_text(values[key] + "\n")
                script = script.replace(SOURCES[key][0], str(node))
            out = subprocess.run(["sh"], text=True, input=script, check=True, capture_output=True)
            self.assertIn("irfan_probe_gaming_sample", props)
            for line in ("battery_pct,3,outside", "battery_deci_c,-10,outside",
                         "available_kib,1000000,ok", "current_ua,-4200000,ok",
                         "cpu_policy0_khz,unknown,missing"):
                self.assertIn(line, out.stdout)

    def test_invalid_inputs(self):
        for invalid in ({"samples": True}, {"interval_s": 0}, {"id": "a\nboot=1"},
                        {"metrics": {"any_file": [0, 1]}}, {"metrics": {"battery_pct": [60, 40]}}):
            with self.assertRaises(ValueError):
                render({**self.spec, **invalid})
