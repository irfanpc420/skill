"""Offline tests using local files, synthetic headers and simulated Android commands."""
import io
import os
from pathlib import Path
import shutil
import struct
import subprocess
import tempfile
import unittest
from zipfile import ZipFile

from scripts import driver_check, module_tool


def fake_ko():
    buf = bytearray(320)
    buf[:7] = b"\x7fELF\x02\x01\x01"
    struct.pack_into("<HH", buf, 16, 1, 183)
    struct.pack_into("<Q", buf, 40, 64)
    struct.pack_into("<HHH", buf, 58, 64, 3, 1)
    names = b"\0.modinfo\0"
    meta = b"vermagic=5.15-lab SMP preempt\0"
    struct.pack_into("<QQ", buf, 128 + 24, 256, len(names))
    struct.pack_into("<I", buf, 192, 1)
    struct.pack_into("<QQ", buf, 192 + 24, 270, len(meta))
    buf[256:256 + len(names)] = names
    buf[270:270 + len(meta)] = meta
    return bytes(buf)


class CheckTests(unittest.TestCase):
    def test_arm64(self):
        f = driver_check.inspect(fake_ko())
        self.assertEqual(driver_check.compare(f, "arm64", "5.15-lab"), [])
        self.assertEqual(driver_check.compare(f, "x86_64", "6.1"), ["arch", "release"])

    def test_corrupt_input(self):
        for data in (b"", b"PK", fake_ko()[:245], fake_ko()[:275],
                     fake_ko().replace(b"vermagic", b"xxxxxxxx")):
            with self.assertRaises(ValueError):
                driver_check.inspect(data)

    def test_package(self):
        ids = set()
        for profile in module_tool.PROFILES:
            data = module_tool.package(profile)
            self.assertEqual(module_tool.package(profile), data)
            with ZipFile(io.BytesIO(data)) as z:
                self.assertIsNone(z.testzip())
                self.assertEqual(z.namelist(), ["module.prop", "action.sh"])
                self.assertEqual(z.getinfo("action.sh").external_attr >> 16 & 0o777, 0o755)
                self.assertNotIn(b"\r", z.read("action.sh"))
                props = dict(line.split("=", 1) for line in z.read("module.prop").decode().splitlines())
                ids.add(props["id"])
                self.assertTrue(props["versionCode"].isdigit())
        self.assertEqual(len(ids), len(module_tool.PROFILES))

    def test_tamper(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "test.zip"
            data = module_tool.package("touch")
            path.write_bytes(data)
            module_tool.verify(path, data)
            path.write_bytes(data + b"unexpected")
            with self.assertRaises(ValueError):
                module_tool.verify(path, data)


@unittest.skipUnless(os.name == "posix" and shutil.which("sh"), "Requires a POSIX shell")
class ActionTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.folder = Path(temp.name)
        self.state = self.folder / "state"
        self.shell = shutil.which("sh")
        self.stub("am", "echo 10")
        self.stub("settings", """[ "$1" = --user ] && [ "$2" = 10 ] &&
[ "$4" = system ] && [ "$5" = show_touches ] || exit 2
case "$3" in
  get) read -r flag < state; echo "$flag" ;;
  put) echo "$6" > state ;;
  *) exit 2 ;;
esac""")

    def stub(self, name, body):
        path = self.folder / name
        path.write_text("#!/bin/sh\n" + body + "\n")
        path.chmod(0o700)

    def invoke(self, profile, action=None):
        if action is None:
            with ZipFile(io.BytesIO(module_tool.package(profile))) as z:
                action = z.read("action.sh").decode()
        return subprocess.run([self.shell], input=action, text=True, capture_output=True,
                              cwd=self.folder, env={"PATH": str(self.folder)}, timeout=5)

    def test_syntax(self):
        for path in (module_tool.ROOT / "templates").glob("*.sh"):
            subprocess.run([self.shell, "-n", str(path)], check=True)

    def test_toggle_and_restore(self):
        self.state.write_text("0\n")
        for expected in ("1\n", "0\n"):
            self.assertEqual(self.invoke("touch").returncode, 0)
            self.assertEqual(self.state.read_text(), expected)

    def test_unknown_untouched(self):
        self.state.write_text("null\n")
        self.assertNotEqual(self.invoke("touch").returncode, 0)
        self.assertEqual(self.state.read_text(), "null\n")

    def test_denied(self):
        self.stub("settings", '[ "$3" = get ] && echo 0 || exit 1')
        self.assertNotEqual(self.invoke("touch").returncode, 0)

    def test_pulse_fixture(self):
        action = (module_tool.ROOT / "templates/pulse.sh").read_text()
        action = action.replace("node=/sys/bus/platform/devices/irfan_pulse", "node=.")
        self.assertNotEqual(self.invoke("pulse", action).returncode, 0)
        (self.folder / "count").write_text("0\n")
        (self.folder / "pulse").write_text("")
        self.stub("cat", 'read -r value < pulse || value=0; echo "$value"')
        self.assertEqual(self.invoke("pulse", action).returncode, 0)
        self.assertEqual((self.folder / "pulse").read_text(), "1\n")
