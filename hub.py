"""Find, try and install individual developer skills from a trusted local checkout."""
import argparse
from pathlib import Path
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parent


def catalog():
    result = {}
    for path in sorted(ROOT.glob("*/SKILL.md")):
        if path.parent.is_symlink() or path.is_symlink():
            raise ValueError("Use real directories for installed skills")
        header = path.read_text(encoding="utf-8").split("---", 2)[1]
        values = dict(line.split(": ",1) for line in header.splitlines() if ": " in line)
        if values["name"] != path.parent.name:
            raise ValueError("Mismatched skill name " + path.parent.name)
        result[path.parent.name] = values["description"].strip('"')
    return result


def install(source, directory):
    target = directory.expanduser().resolve() / source.name
    if target.is_relative_to(source.resolve()):
        raise ValueError("Choose a destination outside the source skill")
    if any(p.is_symlink() for p in source.rglob("*")):
        raise ValueError("Symlink in source tree")
    if target.exists() or target.is_symlink():
        raise ValueError(f"Preserving existing installation at {target}")
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copytree(source, target, ignore=shutil.ignore_patterns(
        ".git", ".godot", "__pycache__", "*.pyc", ".venv", ".env", ".env.*"))
    return target


def main():
    names = catalog()
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="action", required=True)
    commands.add_parser("list").add_argument("keywords", nargs="*")
    for action in ("test", "install", "demo"):
        sub = commands.add_parser(action)
        sub.add_argument("skill", choices=names)
        if action == "install":
            sub.add_argument("--to", type=Path, required=True, help="Parent skills folder")
    args = parser.parse_args()
    if args.action == "list":
        for name, desc in names.items():
            if all(term.casefold() in (name+" "+desc).casefold() for term in args.keywords):
                print(f"{name:<34} {desc}")
        return 0
    skill = ROOT / args.skill
    if args.action == "install":
        try:
            print(install(skill, args.to))
        except (OSError, ValueError) as exc:
            parser.error(str(exc))
        return 0
    if args.action == "test":
        cmd = ["-m", "unittest", "discover", "-s", "tests", "-v"]
    else:
        commands = {
            "android-root-guide":["-m","unittest","discover","-s","tests","-p","test_ota.py"],
            "android-3d-game-developer":["scripts/frame_budget.py","examples/frames.csv"],
            "rooted-android-driver-engineer":["-m","unittest","discover","-s","tests","-p","test_profile.py"],
            "senior-web-developer":["-m","unittest","discover","-s","tests","-p","test_reservations.py"],
            "web-android-reverse-engineering":["scripts/analyze.py","har","examples/before.har","--compare","examples/after.har"],
        }
        cmd = commands.get(args.skill, ["scripts/tool.py","examples/case.json"])
    return subprocess.run([sys.executable, "-B", *cmd], cwd=skill).returncode


if __name__ == "__main__":
    sys.exit(main())
