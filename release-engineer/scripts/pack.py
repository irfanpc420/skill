"""Package explicitly selected, reviewed files in a new ZIP."""
import argparse
import json
from pathlib import Path
from tool import archive, check, manifest

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("root",type=Path)
parser.add_argument("out",type=Path)
parser.add_argument("files",nargs="+")
args = parser.parse_args()
try:
    root = args.root.resolve(strict=True)
    files = {}
    remaining = 64 * 1024**2
    for name in args.files:
        check(name)
        path = root
        for part in name.split("/"):
            path = path / part
            if path.is_symlink():
                raise ValueError("Symbolic link")
        if name in files or not path.is_file() or not path.resolve().is_relative_to(root):
            raise ValueError("Invalid or duplicate file")
        remaining -= path.stat().st_size
        if remaining < 0:
            raise ValueError("Package too large")
        files[name] = path.read_bytes()
    data = archive(files)
    with args.out.open("xb") as stream:
        stream.write(data)
    print(json.dumps(manifest(files,data),indent=2))
except (OSError,ValueError) as exc:
    parser.error(str(exc))
