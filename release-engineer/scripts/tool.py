"""Generate a deterministic uncompressed data archive with normalized metadata."""
import hashlib
import io
import zipfile
import unicodedata
import re


def check(name):
    if (not name or "\\" in name or ":" in name or
            any(p in ("", ".", "..") for p in name.split("/")) or not name.isprintable()):
        raise ValueError("Expected portable relative file name")

    for part in name.split("/"):
        stem = part.split(".")[0].rstrip().upper()
        if (part.endswith((" ", ".")) or any(c in part for c in '<>"|?*')
                or re.fullmatch(r"CON|PRN|AUX|NUL|(?:COM|LPT)[1-9¹²³]", stem)):
            raise ValueError("Invalid Windows path component")


def archive(files):
    if not files or sum(map(len,files.values())) > 64 * 1024**2:
        raise ValueError("Empty or oversized package")
    output = io.BytesIO()
    seen, dirs = set(), set()
    with zipfile.ZipFile(output, "w") as z:
        for name, content in sorted(files.items()):
            check(name)
            key = unicodedata.normalize("NFC", name.casefold())
            parts = key.split("/")
            parents = {"/".join(parts[:i]) for i in range(1, len(parts))}
            if key in seen or key in dirs or parents & seen:
                raise ValueError("Portable name collision")
            seen.add(key)
            dirs.update(parents)
            meta = zipfile.ZipInfo(name, (2000,1,1,0,0,0))
            meta.create_system = 3
            meta.external_attr = 0o100644 << 16
            z.writestr(meta, content)
    return output.getvalue()


def manifest(files, data):
    return {"sha256":hashlib.sha256(data).hexdigest(), "bytes":len(data),
            "files":{k:hashlib.sha256(v).hexdigest() for k,v in sorted(files.items())}}


def run(case):
    files = {name:text.encode("utf-8") for name,text in case["files"].items()}
    current = manifest(files, archive(files))
    if "baseline" in case:
        prior = case["baseline"]["files"]
        now = current["files"]
        current["delta"] = {
            "added": sorted(now.keys()-prior.keys()), "removed": sorted(prior.keys()-now.keys()),
            "modified": sorted(k for k in now.keys() & prior.keys() if now[k] != prior[k])}
    return current


def main():
    import argparse
    import json
    from pathlib import Path

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", type=Path)
    args = parser.parse_args()
    try:
        value = json.loads(args.case.read_text(encoding="utf-8-sig"))
        if not isinstance(value, dict):
            raise ValueError("Expected a JSON object")
        print(json.dumps(run(value), ensure_ascii=False, indent=2, allow_nan=False))
    except (OSError, ValueError, TypeError, KeyError, AttributeError, IndexError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
