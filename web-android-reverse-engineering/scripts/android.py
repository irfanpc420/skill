"""Small offline inventory for ordinary, unencrypted APKs. No archive extraction."""
import re
import struct
import zipfile
from collections import Counter

TAGS = {"activity", "activity-alias", "service", "receiver", "provider",
        "uses-permission", "uses-feature"}


def string_pool(data, header):
    count, _, flags, start, _ = struct.unpack_from("<5I", data, 8)
    if header < 28 or count > 100000 or not header + count * 4 <= start <= len(data):
        raise ValueError("invalid string pool")
    cache = {}

    def read(index):
        if index in cache:
            return cache[index]
        if index >= count:
            raise ValueError("bad string index")
        offset = start + struct.unpack_from("<I", data, header + index * 4)[0]
        if flags & 0x100:
            offset += 2 if data[offset] & 128 else 1
            size = data[offset]
            offset += 1
            if size & 128:
                size = ((size & 127) << 8) + data[offset]
                offset += 1
            encoding = "utf-8"
        else:
            size = struct.unpack_from("<H", data, offset)[0]
            offset += 2
            if size & 0x8000:
                size = ((size & 32767) << 16) + struct.unpack_from("<H", data, offset)[0]
                offset += 2
            size *= 2
            encoding = "utf-16-le"
        if size > 8192 or offset + size > len(data):
            raise ValueError("unexpected string length")
        cache[index] = bytes(data[offset:offset+size]).decode(encoding)
        return cache[index]
    return read


def manifest(raw):
    kind, pos, end = struct.unpack_from("<HHI", raw)
    if kind != 3 or pos != 8 or end != len(raw):
        raise ValueError("expected compiled Android XML")
    values = {}
    counts = Counter()
    read = None
    while pos < end:
        kind, header, size = struct.unpack_from("<HHI", raw, pos)
        if not 8 <= header <= size or pos + size > end:
            raise ValueError("invalid chunk")
        chunk = memoryview(raw)[pos:pos+size]
        if kind == 1:
            read = string_pool(chunk, header)
        if kind == 0x102:
            if not read or header < 16:
                raise ValueError("missing string pool")
            index, first, stride, count = struct.unpack_from("<IHHH", chunk, header + 4)
            tag = read(index)
            if tag in TAGS:
                counts[tag] += 1
            if first < 20 or stride < 20 or header + first + stride * count > size:
                raise ValueError("invalid attribute table")
            wanted = {"manifest": {"package", "versionName", "versionCode"},
                      "uses-sdk": {"minSdkVersion", "targetSdkVersion"}}.get(tag, set())
            for i in range(count) if wanted else ():
                offset = header + first + i * stride
                key = read(struct.unpack_from("<I", chunk, offset + 4)[0])
                if key not in wanted:
                    continue
                dtype, value = struct.unpack_from("<BI", chunk, offset + 15)
                if dtype == 3:
                    values[key] = read(value)[:160]
                elif dtype in (16, 17):
                    values[key] = value
                else:
                    values[key] = None
        pos += size
    if not values.get("package"):
        raise ValueError("missing package")
    return {"identity": values, "declarations": dict(counts)}


def dex_counts(header, size):
    if (len(header) != 112 or not re.fullmatch(rb"dex\n0(35|37|38|39|40)\x00", header[:8])
            or struct.unpack_from("<3I", header, 32) != (size, 112, 0x12345678)):
        return None
    result = {}
    for label, at, width in (("method_ids", 88, 8), ("class_defs", 96, 32)):
        count, offset = struct.unpack_from("<II", header, at)
        if count and (offset < 112 or offset + count * width > size):
            raise ValueError("invalid DEX bounds")
        result[label] = count
    return result


def inventory(path):
    groups, abis = Counter(), Counter()
    dex = {}
    with zipfile.ZipFile(path) as archive:
        items = archive.infolist()
        if len(items) > 60000 or len({i.filename for i in items}) != len(items):
            raise ValueError("ambiguous archive")
        info = archive.getinfo("AndroidManifest.xml")
        if info.file_size > 4 * 1024**2:
            raise ValueError("oversized manifest")
        with archive.open(info) as stream:
            result = manifest(stream.read(4 * 1024**2 + 1))
        for item in items:
            name = item.filename
            if item.flag_bits & 1:
                raise ValueError("encrypted archive")
            group = "other"
            if re.fullmatch(r"classes(?:[0-9]+)?\.dex", name):
                group = "dex"
                if len(dex) >= 128:
                    raise ValueError("too many DEX entries")
                with archive.open(item) as stream:
                    dex[name] = dex_counts(stream.read(112), item.file_size)
            elif re.fullmatch(r"lib/[^/]+/[^/]+\.so", name):
                group = "native"
                abi = name.split("/")[1]
                abis[abi if abi in {"armeabi-v7a", "arm64-v8a", "x86", "x86_64",
                                    "riscv64", "armeabi"} else "other"] += 1
            elif name.startswith("assets/"):
                group = "assets"
            elif name.startswith("res/") or name == "resources.arsc":
                group = "resources"
            groups[group] += item.file_size
    return dict(result, abis=dict(abis), dex=dex, uncompressed_bytes=dict(groups))
