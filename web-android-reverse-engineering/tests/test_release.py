import tempfile
import unittest
from pathlib import Path
from zipfile import ZipFile
from scripts.apk_delta import compare
from scripts.web import lookup


class ReleaseTests(unittest.TestCase):
    def test_delta(self):
        with tempfile.TemporaryDirectory() as d:
            first, second = Path(d)/"first", Path(d)/"second"
            for path, n in [(first, 1), (second, 5)]:
                with ZipFile(path, "w") as z:
                    z.writestr("AndroidManifest.xml", b"x")
                    z.writestr("assets/private", b"A" * n)
                    if n == 1:
                        z.writestr("res/test", b"ABC")
            result = compare(first, second)
            self.assertEqual(result["packed_by_group"], {"assets":4, "res":-3})
            self.assertEqual(result["container_delta"] + 1, result["apk_delta"])
            self.assertNotIn("private", str(result))
            self.assertIn("assets/private", str(compare(first, second, True)))

    def test_offsets(self):
        section = {"offset":{"line":1, "column":7},
                   "map":{"version":3, "sources":["a.js"], "mappings":"AAAA;AACA"}}
        data = {"version":3, "sections":[section]}
        self.assertIsNone(lookup(data, 2, 6)["position"])
        self.assertEqual(lookup(data, 2, 7)["position"]["generated_segment"], 7)
        self.assertEqual(lookup(data, 3, 0)["position"]["original_line"], 2)
        data["sections"].append(section)
        with self.assertRaises(ValueError):
            lookup(data, 2, 7)

    def test_no_fetch(self):
        with self.assertRaises(ValueError):
            lookup({"version":3, "sections":[{"offset":{"line":0, "column":0},
                   "url":"https://example.invalid"}]}, 1, 0)

    def test_native_budget(self):
        with tempfile.TemporaryDirectory() as d:
            a, b = Path(d) / "a", Path(d) / "b"
            for path, abi in [(a, "x86"), (b, "arm64-v8a")]:
                with ZipFile(path, "w") as z:
                    z.writestr("AndroidManifest.xml", b"x")
                    z.writestr(f"lib/{abi}/libsample.so", b"body")
            delta = compare(a, b)["native_packed_by_abi"]
            self.assertEqual(delta, {"x86": -4, "arm64-v8a": 4})

    def test_custom_directory_privacy(self):
        with tempfile.TemporaryDirectory() as d:
            a, b = Path(d) / "a", Path(d) / "b"
            for path in (a, b):
                with ZipFile(path, "w") as z:
                    z.writestr("AndroidManifest.xml", b"x")
                    if path == b:
                        z.writestr("lib/private/libsample.so", b"abc")
            self.assertNotIn("private", str(compare(a, b)))
