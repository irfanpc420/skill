"""Import verified project sources from the dedicated Threshold Studio reference repository."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import tempfile
from urllib.request import urlopen

INDEX = json.loads((Path(__file__).resolve().parents[1]/"references/studies.json").read_text(encoding="utf-8"))
REV = INDEX["revision"]
REPO = "irfanpc420/threshold-studio"


def get_file(url):
    with urlopen(url, timeout=30) as stream:
        return stream.read(8 * 1024**2 + 1)


def import_study(name, out, fetch=get_file):
    if out.exists():
        raise ValueError("Choose a fresh directory")
    out.parent.mkdir(exist_ok=True, parents=True)
    with tempfile.TemporaryDirectory(dir=out.parent) as tmp:
        folder = Path(tmp)/"project"
        folder.mkdir()
        for filename, expected in INDEX["studies"][name].items():
            if not re.fullmatch("[A-Za-z0-9_-]+[.](json|md|webp|webm)", filename):
                raise ValueError("Invalid asset path")
            url = f"https://raw.githubusercontent.com/{REPO}/{REV}/{name}/{filename}"
            data = fetch(url)
            if len(data) > 8 * 1024**2 or hashlib.sha256(data).hexdigest() != expected:
                raise ValueError("Asset size or digest mismatch for " + filename)
            (folder/filename).write_bytes(data)
        folder.rename(out)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("name", choices=INDEX["studies"])
    parser.add_argument("--out", type=Path, help="Import into a fresh folder. Without this, show link only.")
    args = parser.parse_args()
    print(f"https://github.com/{REPO}/tree/{REV}/{args.name}", flush=True)
    if args.out:
        try:
            import_study(args.name, args.out)
        except (ValueError, OSError) as exc:
            parser.error(str(exc))


if __name__ == "__main__":
    main()
