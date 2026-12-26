import json
from pathlib import Path
import unittest

from scripts import tool


class WorkflowTests(unittest.TestCase):
    def setUp(self):
        self.case = json.loads(Path("examples/case.json").read_text(encoding="utf-8"))

    def test_roundtrip(self):
        self.assertTrue(tool.run(self.case)["reapplied"])

    def test_data_loss(self):
        self.case["down"] += " DELETE FROM notes;"
        with self.assertRaisesRegex(ValueError, "Rollback"):
            tool.run(self.case)

    def test_no_attached_database(self):
        self.case["up"] = "ATTACH ':memory:' AS extra;"
        with self.assertRaises(ValueError):
            tool.run(self.case)

    def test_write_isolated(self):
        probe = ["INSERT INTO notes(title) VALUES(?)", ["New"], [["SELECT sum(pinned) FROM notes", 0]]]
        self.case["write_probes"] = [probe, probe]
        self.assertEqual(tool.run(self.case)["probes_per_run"], 2)

    def test_new_client_invariant(self):
        self.case["write_probes"] = [["UPDATE notes SET pinned=1", [],
                                      [["SELECT sum(pinned) FROM notes", 0]]]]
        with self.assertRaisesRegex(ValueError, "Invariant"):
            tool.run(self.case)

    def test_probe_state_is_isolated(self):
        self.case["write_probes"][1][2].append(["SELECT count(*) FROM notes", 1])
        self.assertTrue(tool.run(self.case)["reapplied"])
