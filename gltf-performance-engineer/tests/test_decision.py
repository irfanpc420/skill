import json
from pathlib import Path
import unittest
from scripts import tool as lab


class DecisionTests(unittest.TestCase):
    def test_shared(self):
        case = json.loads(Path("examples/case.json").read_text(encoding="utf-8"))
        self.assertEqual(lab.run(case)["mesh_costs"], [dict(mesh=0, triangles=10, submissions=2)])

    def test_other_scene(self):
        case = json.loads(Path("examples/case.json").read_text(encoding="utf-8"))
        self.assertEqual(lab.run(dict(case, scene_index=1))["mesh_costs"][0]["mesh"], 1)
