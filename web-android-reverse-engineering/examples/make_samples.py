"""Write minimal synthetic APK-shaped ZIPs for parser exercises. Not installable."""
import struct
import sys
import zipfile
from pathlib import Path

P = struct.pack
NONE = 0xffffffff


def xml(version, utf8=True):
    words = ["manifest", "package", "demo.reader", "versionCode", "uses-sdk",
             "targetSdkVersion", "activity", "application", "uses-permission"]
    offsets, strings = b"", b""
    for word in words:
        offsets += P("<I", len(strings))
        if utf8:
            strings += bytes([len(word), len(word)]) + word.encode() + b"\0"
        else:
            strings += P("<H", len(word)) + word.encode("utf-16-le") + b"\0\0"
    strings += b"\0" * (-len(strings) % 4)
    start = 28 + len(offsets)
    pool = P("<HH6I", 1, 28, start + len(strings), len(words), 0,
             256 if utf8 else 0, start, 0) + offsets + strings

    def node(tag, attrs=(), children=b""):
        table = b"".join(P("<IIIHBBI", NONE, name, NONE, 8, 0, kind, value)
                         for name, kind, value in attrs)
        opening = P("<HHIII", 0x102, 16, 36 + len(table), 1, NONE)
        extension = P("<II6H", NONE, tag, 20, 20, len(attrs), 0, 0, 0)
        closing = P("<HHIIIII", 0x103, 16, 24, 1, NONE, NONE, tag)
        return opening + extension + table + children + closing

    children = node(4, [(5, 16, 33 + version)]) + node(8) + node(7, children=node(6) * version)
    body = pool + node(0, [(1, 3, 2), (3, 16, version)], children)
    return P("<HHI", 3, 8, len(body) + 8) + body


def sample(path, version):
    dex = bytearray(112 + version * 8)
    dex[:8] = b"dex\n039\0"
    struct.pack_into("<III", dex, 32, len(dex), 112, 0x12345678)
    struct.pack_into("<II", dex, 88, version, 112)
    with zipfile.ZipFile(path, "x") as archive:
        archive.writestr("AndroidManifest.xml", xml(version, utf8=version == 1))
        archive.writestr("classes.dex", dex)
        archive.writestr("assets/help.txt", "demo" * version)
        archive.writestr("lib/arm64-v8a/libdemo.so", b"placeholder")


if __name__ == "__main__":
    folder = Path(sys.argv[1] if len(sys.argv) > 1 else "samples")
    folder.mkdir(exist_ok=False)
    for i in (1, 2):
        sample(folder / f"demo-{i}.apk", i)
