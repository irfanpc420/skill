import json
import struct
import tempfile
import unittest
import zipfile
from pathlib import Path

from examples.make_samples import sample, xml
from scripts import analyze, android, web

DEMO = Path(__file__).resolve().parents[1] / "examples"


class WebTests(unittest.TestCase):
    def test_delta_and_preceding_segment(self):
        pos = analyze.collect("map", DEMO / "profile.map", 1, 10)["facts"]["position"]
        self.assertEqual((pos["source_file"], pos["original_column"], pos["exact"]),
                         ("Save.ts", 4, False))

    def test_unmapped_and_next_line(self):
        data = json.loads((DEMO / "profile.map").read_text())
        self.assertEqual(web.lookup(data, 2, 0)["position"]["original_line"], 2)
        self.assertIsNone(web.lookup(data, 2, 5)["position"])
        self.assertIsNone(web.lookup(data, 3, 0)["position"])

    def test_invalid_mapping(self):
        for code in ("g", "ACAA", "A!", "AA", "AAAAA"):
            with self.assertRaises((ValueError, KeyError)):
                web.lookup(dict(version=3, sources=["x"], names=[], mappings=code), 1, 0)

    def test_no_headers_or_bodies(self):
        data = {"log": {"entries": [{"time": -1, "request": {"url": "PRIVATE"},
                "response": {"status": 304, "bodySize": -1, "headers": ["PRIVATE"],
                "content": {"text": "PRIVATE", "mimeType": "PRIVATE"}}}]}}
        result = web.summary(data)
        self.assertNotIn("PRIVATE", json.dumps(result))
        self.assertIsNone(result["p95_ms"])
        self.assertEqual(result["known_body_count"], 0)

    def test_har_diff(self):
        a, b = [analyze.collect("har", DEMO / name)["facts"] for name in ("before.har", "after.har")]
        deltas = {r["field"]: r.get("delta") for r in analyze.changes(a, b)}
        self.assertEqual(deltas["known_body_bytes"], 19400)
        self.assertEqual(deltas["p95_ms"], 70)


class PackageTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.folder = Path(temp.name)

    def test_two_string_encodings(self):
        for utf8 in (True, False):
            manifest = android.manifest(xml(2, utf8))
            self.assertEqual(manifest["identity"]["package"], "demo.reader")
            self.assertEqual(manifest["identity"]["targetSdkVersion"], 35)
            self.assertEqual(manifest["declarations"]["activity"], 2)

    def test_compare_packages(self):
        reports = []
        for version in (1, 2):
            path = self.folder / str(version)
            sample(path, version)
            facts = analyze.collect("apk", path)["facts"]
            self.assertEqual(facts["abis"], {"arm64-v8a": 1})
            self.assertEqual(facts["dex"]["classes.dex"]["method_ids"], version)
            reports.append(facts)
        fields = {r["field"] for r in analyze.changes(*reports)}
        self.assertIn("identity.versionCode", fields)
        self.assertIn("declarations.activity", fields)

    def test_bad_chunk_size(self):
        doc = bytearray(xml(1))
        struct.pack_into("<I", doc, 12, 0)
        with self.assertRaises(ValueError):
            android.manifest(doc)

    def test_unsupported_dex_and_table_bounds(self):
        self.assertIsNone(android.dex_counts(b"", 0))
        header = bytearray(112)
        header[:8] = b"dex\n039\0"
        struct.pack_into("<III", header, 32, 112, 112, 0x12345678)
        struct.pack_into("<II", header, 88, 1, 112)
        with self.assertRaises(ValueError):
            android.dex_counts(header, len(header))

    def test_archive_never_extracted(self):
        path = self.folder / "example.apk"
        with zipfile.ZipFile(path, "w") as archive:
            archive.writestr("AndroidManifest.xml", xml(1))
            archive.writestr("nested/private.txt", "secret")
        android.inventory(path)
        self.assertEqual(list(self.folder.iterdir()), [path])
