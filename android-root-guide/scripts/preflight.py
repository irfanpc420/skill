"""Collect a small, serial-free Android report without changing boot state."""
import argparse
import json
import re
import subprocess
import sys

PROPERTIES = (
    "ro.product.model", "ro.product.device", "ro.build.fingerprint",
    "ro.build.display.id", "ro.build.version.security_patch",
    "ro.product.cpu.abi", "ro.boot.slot_suffix", "ro.boot.flash.locked",
    "ro.boot.verifiedbootstate",
)
VARIABLES = ("product", "is-userspace", "current-slot", "unlocked")


class ProbeError(Exception):
    """A failure safe to display without exposing raw tool output."""


def run(*args):
    try:
        result = subprocess.run(args, capture_output=True, text=True,
                                errors="replace", timeout=10, check=False)
    except (OSError, subprocess.TimeoutExpired):
        raise ProbeError(f"Check {args[0]} on PATH, USB access and connection.") from None
    return result.returncode, result.stdout, result.stderr


def collect(mode, execute=run):
    code, output, _ = execute(mode, "devices")
    if code:
        raise ProbeError("Device enumeration failed. Check Platform-Tools.")
    rows = [line.split() for line in output.splitlines()
            if line.strip() and not line.startswith(("List of devices attached", "* "))]
    if len(rows) != 1 or len(rows[0]) < 2:
        raise ProbeError("Connect exactly one device in the selected mode.")
    serial, state = rows[0][:2]
    if state == "unauthorized":
        raise ProbeError("Authorize this computer on the unlocked phone.")
    if state != ("device" if mode == "adb" else "fastboot"):
        raise ProbeError("Check device mode, USB permissions and connection.")
    report = {"transport": mode}

    def query(*args):
        status, out, err = execute(mode, "-s", serial, *args)
        if status:
            return None
        if mode == "fastboot":
            match = re.search(r"^(?:\(bootloader\)\s*)?" + re.escape(args[-1])
                              + r":[ \t]*([^\r\n]+)", out + "\n" + err, re.M)
            value = match.group(1).strip() if match else ""
        else:
            value = out.strip()
        if not value or len(value) > 180 or not value.isprintable():
            return None
        return value.replace(serial, "[redacted]")

    if mode == "adb":
        for prop in PROPERTIES:
            report[prop] = query("shell", "getprop", prop)
        report["kernel"] = query("shell", "uname", "-r")
    else:
        for key in VARIABLES:
            report[key] = query("getvar", key)
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mode", choices=("adb", "fastboot"), default="adb")
    args = parser.parse_args()
    try:
        report = collect(args.mode)
    except ProbeError as error:
        print(str(error), file=sys.stderr)
        return 2
    print(json.dumps(report, indent=2))
    if any(item is None for item in report.values()):
        print("Partial report. Treat null as unknown.", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
