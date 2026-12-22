import tempfile
import unittest
from pathlib import Path
from zipfile import ZipFile
from scripts.ota_check import inspect, META


class OtaTests(unittest.TestCase):
    def check(self, extra="", fp="build-A", magic=b"CrAU"):
        with tempfile.TemporaryDirectory() as directory:
            ota = Path(directory) / "fixture.zip"
            with ZipFile(ota, "w") as z:
                z.writestr(META, "ota-type=AB\npre-device=a|b\npost-build=build-A\n"
                           "post-security-patch-level=2025-01-01\n" + extra)
                z.writestr("payload.bin", magic)
            return inspect({"transport":"adb", "ro.product.device":"b", "ro.build.fingerprint":fp,
                            "ro.build.version.security_patch":"2025-01-01"}, ota)

    def test_exact(self):
        self.assertEqual(self.check()["result"], "metadata_match_only")

    def test_hold(self):
        for args in ({"fp": "build"}, {"fp": None}, {"extra":"pre-build-incremental=3"},
                     {"extra":"ota-wipe=yes"}, {"extra":"ota-downgrade=yes"}):
            self.assertEqual(self.check(**args)["result"], "hold")

    def test_invalid(self):
        for args in ({"extra":"pre-device=b"}, {"magic":b"junk"}):
            with self.assertRaises(ValueError):
                self.check(**args)
