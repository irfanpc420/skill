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


def compare_modes(adb, fastboot):
    """Reconcile two reports captured by the same operator on one A/B device."""
    if adb.get("transport") != "adb" or fastboot.get("transport") != "fastboot":
        raise ValueError("Supply ADB first and Fastboot second")
    checks = {}
    for name, left, right, mapping in (
        ("slot", "ro.boot.slot_suffix", "current-slot", {"_a": "a", "_b": "b"}),
        ("lock", "ro.boot.flash.locked", "unlocked", {"0": "yes", "1": "no"}),
    ):
        a, b = adb.get(left), fastboot.get(right)
        if a not in mapping or b not in mapping.values():
            checks[name] = "unknown"
        else:
            checks[name] = "consistent" if mapping[a] == b else "conflict"
    checks["mode"] = {"yes": "fastbootd", "no": "bootloader"}.get(
        fastboot.get("is-userspace"), "unknown")
    # Product aliases vary by OEM. A mismatch needs manual review.
    products = (adb.get("ro.product.device"), fastboot.get("product"))
    product = "unknown"
    if all(isinstance(p, str) and p.strip() and "[redacted]" not in p for p in products):
        product = "match" if products[0] == products[1] else "review"
    boot = adb.get("ro.boot.verifiedbootstate")
    expected = {"green": "1", "yellow": "1", "orange": "0"}
    review = []
    if boot is not None and (boot not in expected or expected[boot] != adb.get("ro.boot.flash.locked")):
        review.append("verified_boot_conflict_or_unknown")
    if boot == "yellow":
        review.append("custom_trust_root")
    return {"review": review, "observations": checks, "product_comparison": product, "identity_verified": False,
            "result": "consistent_only" if not review and product != "review" and checks == {
                "slot": "consistent", "lock": "consistent", "mode": "bootloader"} else "hold"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mode", choices=("adb", "fastboot"), default="adb")
    parser.add_argument("--compare", nargs=2, type=argparse.FileType("r", encoding="utf-8-sig"),
                        metavar=("ADB_JSON", "FASTBOOT_JSON"))
    args = parser.parse_args()
    if args.compare:
        try:
            reports = [json.load(stream) for stream in args.compare]
            summary = compare_modes(*reports)
        except (ValueError, AttributeError, TypeError, OSError):
            parser.error("Check local ADB and Fastboot reports")
        print(json.dumps(summary, indent=2))
        return int(summary["result"] == "hold")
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
