"""Inspect an uncompressed ELF64 kernel object locally. Never loads code."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import struct

ARCHES = {62: "x86_64", 183: "arm64"}
MAX_BYTES = 64 * 1024 * 1024


def inspect(data):
    if len(data) < 64 or data[:7] != b"\x7fELF\x02\x01\x01":
        raise ValueError("Need an uncompressed little-endian ELF64 file")
    kind, machine = struct.unpack_from("<HH", data, 16)
    if kind != 1 or machine not in ARCHES:
        raise ValueError("Expected an ARM64 or x86-64 relocatable object")
    start, = struct.unpack_from("<Q", data, 40)
    stride, size, strings = struct.unpack_from("<HHH", data, 58)
    if (stride != 64 or not 0 < strings < size <= 8192 or start < 64
            or start + stride * size > len(data)):
        raise ValueError("Invalid ELF section table")

    def section(i):
        offset, length = struct.unpack_from("<QQ", data, start + i * stride + 24)
        if offset + length > len(data):
            raise ValueError("Truncated section")
        return data[offset:offset + length]

    names = section(strings)
    candidate = None
    for i in range(size):
        name, = struct.unpack_from("<I", data, start + i * stride)
        if names[name:name + 9] == b".modinfo\0":
            if candidate is not None:
                raise ValueError("Ambiguous .modinfo")
            candidate = section(i)
    if not candidate or len(candidate) > 1024 * 1024:
        raise ValueError("Missing or oversized .modinfo")
    entries = [s[9:] for s in candidate.split(b"\0") if s.startswith(b"vermagic=")]
    if len(entries) != 1 or not entries[0].split():
        raise ValueError("Missing or ambiguous vermagic")
    release = entries[0].split()[0].decode("ascii")
    if not re.fullmatch(r"[-a-zA-Z0-9+_.]{1,128}", release):
        raise ValueError("Unexpected release format")
    return {"arch": ARCHES[machine], "release": release,
            "sha256": hashlib.sha256(data).hexdigest()}


def compare(facts, arch, release):
    return [key for key, expected in (("arch", arch), ("release", release))
            if facts[key] != expected]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("ko", type=Path)
    parser.add_argument("--arch", required=True, choices=ARCHES.values())
    parser.add_argument("--release", required=True, help="Exact target uname -r")
    args = parser.parse_args()
    try:
        if not args.ko.is_file() or args.ko.stat().st_size > MAX_BYTES:
            raise ValueError("Expected a regular file up to 64 MiB")
        facts = inspect(args.ko.read_bytes())
        facts["mismatch"] = compare(facts, args.arch, args.release)
        facts["scope"] = "Architecture and release only. KMI, symbols, config and trust unverified."
        print(json.dumps(facts, indent=2))
        return int(bool(facts["mismatch"]))
    except (OSError, ValueError, struct.error) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    raise SystemExit(main())
