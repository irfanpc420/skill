"""Run from the skill directory with python -m unittest discover -s tests."""
import json
import subprocess
import unittest
from unittest.mock import Mock, patch

from scripts import preflight as probe


class ReportTests(unittest.TestCase):
    def test_refuses_invalid_targets_before_querying(self):
        for mode, output in [
            ("adb", "List of devices attached\n"),
            ("adb", "PRIVATE\tunauthorized"),
            ("adb", "PRIVATE\toffline"),
            ("adb", "PRIVATE\tsideload"),
            ("adb", "PRIVATE\tdevice\nOTHER\tdevice"),
            ("fastboot", "PRIVATE fastboot\nOTHER fastboot"),
            ("fastboot", "PRIVATE no permissions"),
        ]:
            with self.subTest(output=output):
                execute = Mock(return_value=(0, output, ""))
                with self.assertRaises(probe.ProbeError) as result:
                    probe.collect(mode, execute)
                self.assertNotIn("PRIVATE", str(result.exception))
                execute.assert_called_once_with(mode, "devices")

    def test_android_queries_are_scoped_and_redacted(self):
        def execute(*args):
            if args == ("adb", "devices"):
                return 0, "List of devices attached\nPRIVATE\tdevice\n", ""
            self.assertEqual(args[:4], ("adb", "-s", "PRIVATE", "shell"))
            self.assertIn(args[4:], [("getprop", key) for key in probe.PROPERTIES]
                          + [("uname", "-r")])
            return 0, "Model PRIVATE\n", ""

        report = probe.collect("adb", execute)
        self.assertNotIn("PRIVATE", json.dumps(report))
        self.assertEqual(report["kernel"], "Model [redacted]")

    def test_fastboot_handles_both_streams_and_unknown_values(self):
        def execute(*args):
            if args == ("fastboot", "devices"):
                return 0, "PRIVATE fastboot", ""
            self.assertEqual(args[:4], ("fastboot", "-s", "PRIVATE", "getvar"))
            return {
                "product": (0, "product: test\n", ""),
                "is-userspace": (0, "", "(bootloader) is-userspace: yes\nFinished."),
                "current-slot": (0, "", "current-slot: b\n"),
                "unlocked": (1, "", "FAILED PRIVATE"),
            }[args[4]]

        self.assertEqual(probe.collect("fastboot", execute), {
            "transport": "fastboot", "product": "test", "is-userspace": "yes",
            "current-slot": "b", "unlocked": None,
        })

    def test_errors_do_not_echo_command(self):
        for error in (FileNotFoundError(), subprocess.TimeoutExpired("PRIVATE", 10)):
            with patch("subprocess.run", side_effect=error):
                with self.assertRaises(probe.ProbeError) as result:
                    probe.run("adb", "-s", "PRIVATE", "shell", "uname", "-r")
                self.assertNotIn("PRIVATE", str(result.exception))

    def test_consistent_only(self):
        adb = {"transport": "adb", "ro.boot.slot_suffix": "_b", "ro.boot.flash.locked": "1"}
        fb = {"transport": "fastboot", "current-slot": "b", "unlocked": "no", "is-userspace": "no"}
        report = probe.compare_modes(adb, fb)
        self.assertEqual(report["result"], "consistent_only")
        self.assertFalse(report["identity_verified"])

    def test_stop_on_conflict_or_missing(self):
        adb = {"transport": "adb", "ro.boot.slot_suffix": "_a", "ro.boot.flash.locked": "0"}
        fb = {"transport": "fastboot", "current-slot": "a", "unlocked": "yes", "is-userspace": "no"}
        for change in ({"current-slot": "b"}, {"unlocked": None}, {"is-userspace": "yes"}):
            self.assertEqual(probe.compare_modes(adb, {**fb, **change})["result"], "hold")

    def test_product_alias_holds(self):
        adb = {"transport": "adb", "ro.boot.slot_suffix": "_a", "ro.boot.flash.locked": "1",
               "ro.product.device": "sample"}
        fb = {"transport": "fastboot", "current-slot": "a", "unlocked": "no", "is-userspace": "no"}
        self.assertEqual(probe.compare_modes(adb, fb)["product_comparison"], "unknown")
        self.assertEqual(probe.compare_modes(adb, dict(fb, product="other"))["result"], "hold")
        self.assertEqual(probe.compare_modes(adb, dict(fb, product="sample"))["product_comparison"], "match")
