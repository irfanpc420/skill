import json
from pathlib import Path
import unittest
from scripts import tool


class WorkflowTests(unittest.TestCase):
    def setUp(self):
        self.case = json.loads(Path("examples/case.json").read_text(encoding="utf-8"))

    def test_instances(self):
        result = tool.run(self.case)
        self.assertEqual(result["totals"]["triangles"], 10)
        self.assertEqual(result["totals"]["distinct_meshes"], 1)
        self.assertEqual(result["over"], ["triangles"])

    def test_strip(self):
        self.assertEqual(tool.run(dict(self.case, scene_index=1))["totals"]["triangles"], 2)

    def test_cycle(self):
        self.case["asset_data"]["nodes"][0]["children"] = [0]
        with self.assertRaises(ValueError):
            tool.run(self.case)

    def test_instance_mismatch(self):
        attrs = self.case["asset_data"]["nodes"][1]["extensions"]["EXT_mesh_gpu_instancing"]["attributes"]
        attrs["SCALE"] = 1
        with self.assertRaises(ValueError):
            tool.run(self.case)

    def test_glb(self):
        import struct
        import tempfile
        payload = json.dumps(self.case["asset_data"]).encode()
        payload += b" "*(-len(payload)%4)
        header = struct.pack("<4sIII4s", b"glTF", 2, len(payload)+20, len(payload), b"JSON")
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)/"model.glb"
            path.write_bytes(header+payload)
            self.assertEqual(tool.run(tool.document(path))["totals"]["triangles"], 10)
            path.write_bytes(header+payload[:-1])
            with self.assertRaises(ValueError):
                tool.document(path)

    def test_negative_index(self):
        self.case["asset_data"]["nodes"][0]["mesh"] = -1
        with self.assertRaises(ValueError):
            tool.run(self.case)
