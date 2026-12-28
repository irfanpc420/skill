from copy import deepcopy
import unittest

from scripts.tool import run


def ref(s):
    return {"$ref": "#/components/" + s}


def media(schema):
    return {"content": {"application/json": {"schema": schema}}}


class References(unittest.TestCase):
    def setUp(self):
        self.old = {
            "openapi": "3.0.3",
            "paths": {"/jobs": {"post": {
                "parameters": [ref("parameters/Limit")],
                "requestBody": ref("requestBodies/Job"),
                "responses": {"200": ref("responses/Result")}}}},
            "components": {
                "parameters": {"Limit": {"name": "limit", "in": "query", "schema": {"type": "integer"}}},
                "requestBodies": {"Job": media(ref("schemas/Alias"))},
                "responses": {"Result": dict(media(ref("schemas/Output")), description="OK")},
                "schemas": {
                    "Alias": ref("schemas/Job"),
                    "Job": {"type": "object", "properties": {"name": {"type": "string"}}},
                    "Output": {"type": "object", "required": ["id"]},
                },
            },
        }
        self.new = deepcopy(self.old)
        self.c = self.new["components"]

    def compare(self):
        return run({"before": self.old, "after": self.new})

    def test_unchanged_refs_changed_targets(self):
        self.c["schemas"]["Job"]["required"] = ["name"]
        self.c["parameters"]["Limit"]["required"] = True
        result = self.compare()
        self.assertEqual(result["breaking"], 2)
        for detail in ("new required input: name", "new required parameter: query limit"):
            self.assertIn(["break", "POST /jobs", detail], result["findings"])

    def test_added_reference(self):
        self.old["paths"]["/jobs"]["post"].pop("parameters")
        self.c["parameters"]["Limit"]["required"] = True
        self.assertEqual(self.compare()["breaking"], 1)

    def test_path_parameter_override(self):
        path = self.new["paths"]["/jobs"]
        path["parameters"] = [ref("parameters/Limit")]
        path["post"]["parameters"] = [deepcopy(self.c["parameters"]["Limit"])]
        self.c["parameters"]["Limit"]["required"] = True
        self.assertEqual(self.compare()["breaking"], 0)

    def test_escaped_ref_and_array(self):
        for doc in (self.old, self.new):
            schemas = doc["components"]["schemas"]
            schemas["Job"]["properties"]["lines"] = {"type": "array", "items": ref("schemas/A~0~1B%20C")}
            schemas["A~/B C"] = {"type": "object", "properties": {"sku": {"type": "string"}}}
        self.c["schemas"]["A~/B C"]["required"] = ["sku"]
        self.assertIn(["break", "POST /jobs", "new required input: lines[].sku"],
                      self.compare()["findings"])

    def test_loss_in_response(self):
        del self.c["schemas"]["Output"]["required"]
        self.assertIn(["break", "POST /jobs", "response guarantee lost: 200 id"],
                      self.compare()["findings"])

    def test_path_ref_and_header(self):
        for doc in (self.old, self.new):
            doc["components"]["pathItems"] = {"jobs": doc["paths"]["/jobs"]}
            doc["paths"]["/jobs"] = ref("pathItems/jobs")
            doc["openapi"] = "3.1.0"
        self.c["requestBodies"]["Job"]["required"] = True
        self.assertEqual(self.compare()["breaking"], 1)

    def test_recursive(self):
        for doc in (self.old, self.new):
            doc["components"]["schemas"]["Job"]["properties"]["child"] = ref("schemas/Job")
        self.c["schemas"]["Job"]["required"] = ["name"]
        self.assertEqual(self.compare()["breaking"], 1)

    def test_inert_example(self):
        self.c["schemas"]["Job"]["example"] = {"$ref": "file:///unused"}
        self.assertEqual(self.compare()["breaking"], 0)

    def test_missing_and_external_are_not_clean_results(self):
        for target in ("#/missing", "other.json#/job", "https://invalid.example/job", "#/x~2"):
            self.c["schemas"]["Alias"] = {"$ref": target}
            with self.assertRaisesRegex(ValueError, "after:"):
                self.compare()

    def test_cyclic_parameter(self):
        self.c["parameters"]["Limit"] = ref("parameters/Limit")
        with self.assertRaisesRegex(ValueError, "cyclic parameter"):
            self.compare()

    def test_bad_sibling(self):
        self.new["openapi"] = "3.1.0"
        self.c["schemas"]["Alias"]["required"] = ["new"]
        with self.assertRaisesRegex(ValueError, "siblings"):
            self.compare()

    def test_shared_components_do_not_mutate_input(self):
        self.c["parameters"]["Limit"]["required"] = True
        for spec in (self.old, self.new):
            spec["paths"]["/work"] = deepcopy(spec["paths"]["/jobs"])
        snapshot = deepcopy(self.new)
        self.assertEqual(self.compare()["breaking"], 2)
        self.assertEqual(self.new, snapshot)
