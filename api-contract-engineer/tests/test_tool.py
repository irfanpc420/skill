import json
from pathlib import Path
import unittest

from scripts import tool


class WorkflowTests(unittest.TestCase):
    def setUp(self):
        self.case = json.loads(Path("examples/case.json").read_text(encoding="utf-8"))

    def test_required(self):
        self.assertEqual(tool.run(self.case)["breaking"], 1)

    def test_removed_route(self):
        self.case["after"]["paths"] = {}
        self.assertEqual(tool.run(self.case)["findings"][0][2], "operation removed")

    def test_stable(self):
        self.case["after"] = self.case["before"]
        self.assertFalse(tool.run(self.case)["findings"])

    def test_path_override(self):
        param = {"in": "query", "name": "page", "required": True}
        path = self.case["after"]["paths"]["/orders"]
        path["parameters"] = [param]
        self.assertEqual(tool.run(self.case)["breaking"], 2)
        path["post"]["parameters"] = [dict(param, required=False)]
        self.assertEqual(tool.run(self.case)["breaking"], 1)

    def test_header_and_enum(self):
        for version, name, options in [("before", "X-Mode", ["a", "b"]), ("after", "x-mode", ["b"])]:
            self.case[version]["paths"]["/orders"]["parameters"] = [
                {"name": name, "in": "header", "required": True, "schema": {"enum": options}}]
        self.assertEqual(tool.run(self.case)["breaking"], 2)

    def test_new_constraint(self):
        import copy
        self.case["after"] = copy.deepcopy(self.case["before"])
        for key in ("before", "after"):
            path = self.case[key]["paths"]["/orders"]
            path["parameters"] = [{"name": "sort", "in": "query", "schema": {"type": "string"}}]
        path["parameters"][0]["schema"]["enum"] = ["date"]
        self.assertEqual(tool.run(self.case)["breaking"], 1)

    def test_removed_media_and_restricted_body(self):
        for version in ("before", "after"):
            op = self.case[version]["paths"]["/orders"]["post"]
            props = {"city": {"type": "string"}}
            content = {"application/json": {"schema": {"properties": props}}}
            op["requestBody"] = {"content": content}
            if version == "before":
                content["text/plain"] = {}
            else:
                props["city"]["enum"] = ["Dhaka"]
        self.assertEqual(tool.run(self.case)["breaking"], 2)
