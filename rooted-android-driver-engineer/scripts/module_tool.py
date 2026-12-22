"""Build or verify a deterministic manager ZIP from one reviewed shell template."""
import argparse
import hashlib
import io
from pathlib import Path
import stat
import zipfile

ROOT = Path(__file__).resolve().parents[1]
PROFILES = {
    "diagnostics": ("Device Snapshot", "Read battery, CPU, memory and optional virtual counter."),
    "touch": ("Toggle Show Taps", "Action toggles Show taps for the current user. Restore before removal."),
    "pulse": ("Virtual Pulse Test", "Action increments the irfan_pulse test counter on a lab kernel."),
}


def package(profile):
    name, description = PROFILES[profile]
    props = (f"id=irfan_lab_{profile}\nname={name}\nversion=1.0.0\nversionCode=1\n"
             f"author=irfanpc420\ndescription={description}\n")
    action = (ROOT / "templates" / (profile + ".sh")).read_text(encoding="utf-8")
    if not action.startswith("#!/system/bin/sh\n") or "\0" in action:
        raise ValueError("Expected an Android shell action")
    return archive(props, action)


def archive(props, action):
    data = io.BytesIO()
    with zipfile.ZipFile(data, "w") as z:
        for path, body, mode in [("module.prop", props, 0o644), ("action.sh", action, 0o755)]:
            entry = zipfile.ZipInfo(path, date_time=(2025, 1, 1, 0, 0, 0))
            entry.create_system = 3
            entry.external_attr = (stat.S_IFREG | mode) << 16
            z.writestr(entry, body.encode("utf-8"))
    return data.getvalue()


def verify(path, expected):
    with path.open("rb") as stream:
        if stream.read(len(expected) + 1) != expected:
            raise ValueError("ZIP differs from this profile and local template")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("mode", choices=["build", "verify"])
    p.add_argument("profile", choices=sorted(PROFILES))
    p.add_argument("zip", type=Path)
    args = p.parse_args()
    try:
        data = package(args.profile)
        if args.mode == "build":
            with args.zip.open("xb") as stream:
                stream.write(data)
        verify(args.zip, data)
        print("SHA-256", hashlib.sha256(data).hexdigest())
    except (OSError, ValueError) as exc:
        p.error(str(exc))


if __name__ == "__main__":
    main()
