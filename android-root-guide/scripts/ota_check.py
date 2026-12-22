"""Compare a preflight JSON with an Android OTA for current-build stock image sourcing."""
import argparse
import json
from pathlib import Path
from zipfile import BadZipFile, ZipFile

META = "META-INF/com/android/metadata"


def inspect(report, path):
    if not isinstance(report, dict) or report.get("transport") != "adb":
        raise ValueError("Expected an Android ADB preflight report")
    with ZipFile(path) as ota:
        names = ota.namelist()
        if names.count(META) != 1 or names.count("payload.bin") != 1:
            raise ValueError("Need exactly one Android text metadata entry and one payload.bin")
        info = ota.getinfo(META)
        if info.file_size > 65536:
            raise ValueError("Metadata too large")
        meta = {}
        for line in ota.read(info).decode("utf-8").splitlines():
            if not line.strip():
                continue
            key, sep, value = line.partition("=")
            if not sep or not key or key in meta:
                raise ValueError("Ambiguous OTA metadata")
            meta[key] = value
        with ota.open("payload.bin") as payload:
            if payload.read(4) != b"CrAU":
                raise ValueError("Unrecognized payload header")
    findings = []
    for prop, key in (("ro.product.device", "pre-device"), ("ro.build.fingerprint", "post-build"),
                      ("ro.build.version.security_patch", "post-security-patch-level")):
        actual = report.get(prop)
        if (not isinstance(actual, str) or not actual or "[redacted]" in actual
                or not meta.get(key)):
            findings.append(key + ": missing evidence")
        elif actual not in meta[key].split("|"):
            findings.append(key + ": mismatch")
    if any(meta.get(x) for x in ("pre-build", "pre-build-incremental")):
        findings.append("Source-build constraint. Check for an incremental package.")
    if meta.get("ota-type") != "AB":
        findings.append("A/B package type unconfirmed")
    if any(meta.get(x) not in (None, "no", "false", "0") for x in ("ota-wipe", "ota-downgrade")):
        findings.append("Wipe or downgrade flag")
    return {"result": "hold" if findings else "metadata_match_only", "findings": findings,
            "unverified": ["origin and signature", "full payload", "region and conversion",
                           "image and slot", "boot chain and rollback compatibility"]}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("report", type=Path)
    p.add_argument("ota", type=Path)
    args = p.parse_args()
    try:
        report = json.loads(args.report.read_text(encoding="utf-8-sig"))
        result = inspect(report, args.ota)
    except (ValueError, OSError, BadZipFile, RuntimeError, EOFError) as exc:
        p.error(str(exc))
    print(json.dumps(result, indent=2))
    return int(result["result"] == "hold")


if __name__ == "__main__":
    raise SystemExit(main())
