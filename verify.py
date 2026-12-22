"""Run independent tool suites, contract checks and a Godot gameplay test."""
import argparse
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile

ROOT = Path(__file__).resolve().parent
PY = [sys.executable, "-B"]
WEB = ROOT / "senior-web-developer"
RE = ROOT / "web-android-reverse-engineering"
DRIVER = ROOT / "rooted-android-driver-engineer"
GAME = ROOT / "android-3d-game-developer"
ANDROID = ROOT / "android-root-guide"
SKILLS = sorted(path.parent for path in ROOT.glob("*/SKILL.md"))


def require(condition, message):
    if not condition:
        raise ValueError(message)


def run(cwd, argv):
    result = subprocess.run(argv, cwd=cwd, capture_output=True, text=True, timeout=120)
    if result.returncode:
        raise ValueError((result.stderr + result.stdout)[-1800:])
    return result.stdout + result.stderr


def structure():
    for skill in SKILLS:
        content = (skill / "SKILL.md").read_text(encoding="utf-8")
        header = content.split("---", 2)
        require(len(header) == 3 and "name: " + skill.name in header[1].splitlines()
                and "description:" in header[1], skill.name)
        require((skill / "README.md").is_file(), "Missing README")
        for page in skill.rglob("*.md"):
            body = page.read_text(encoding="utf-8")
            for link in re.findall(r"\]\(([^)]+)\)", body):
                if link.startswith(("https://", "http://", "#")):
                    continue
                target = (page.parent / link.partition("#")[0]).resolve()
                require(target.is_file() and target.is_relative_to(skill), f"{page} {link}")
    require({ANDROID, DRIVER, RE, GAME, WEB} <= set(SKILLS), "Missing original package")
    for skill in SKILLS:
        require((skill/"agents/openai.yaml").is_file(), skill.name)
        require(f"]({skill.name}/)" in (ROOT/"README.md").read_text(encoding="utf-8"), skill.name)
    return f"{len(SKILLS)} independent packages"


def demos(folder):
    from hub import install
    for skill in SKILLS:
        run(ROOT, PY + ["hub.py", "demo", skill.name])
        target = install(skill, folder / "installed")
        require((target / "SKILL.md").read_bytes() == (skill / "SKILL.md").read_bytes(), "Copy failure")
        try:
            install(skill, folder / "installed")
        except ValueError:
            continue
        raise ValueError("Existing installation overwritten")
    return f"{len(SKILLS)} demos and protected installs"


def suite(skill):
    output = run(skill, PY + ["-m", "unittest", "discover", "-s", "tests"])
    match = re.search(r"Ran (\d+) tests?", output)
    require(match and int(match[1]) and "skipped=" not in output, output)
    return match[0]


def module_check(folder):
    output = folder / "device"
    run(DRIVER, PY + ["scripts/profile.py", "examples/gaming.json", str(output)])
    with zipfile.ZipFile(output / "gaming_sample.zip") as z:
        require(sorted(z.namelist()) == ["action.sh", "module.prop"], "ZIP layout")
        require(z.read("action.sh") == (output / "action.sh").read_bytes(), "Unmatched source")
    run(output, ["sh", "-n", "action.sh"])
    return "new ZIP, exact source and shell syntax"


def routes(folder):
    cmd = PY + ["scripts/journey.py", "--fixture", "--metrics", "--out", str(folder / "ui")]
    if os.environ.get("SKILL_CHROMIUM"):
        cmd.extend(["--chromium", os.environ["SKILL_CHROMIUM"]])
    rows = json.loads(run(WEB, cmd))
    require({r["viewport"] for r in rows} == {"phone", "tablet", "desktop"}, "Missing viewport")
    for r in rows:
        file = folder / "ui" / (r["viewport"] + ".metrics.json")
        report = json.loads(run(RE, PY + ["scripts/analyze.py", "har", str(file)]))
        require(r["passed"] and report["input"]["facts"]["entries"] == r["finished_requests"]
                and r["finished_requests"] >= 2, "Incomplete navigation or measurement")
    return "three rendered journeys and three parsed reports"


def game(folder):
    project = folder / "tide-relay"
    shutil.copytree(GAME / "starter/tide-relay", project, ignore=shutil.ignore_patterns(".godot"))
    executable = os.environ.get("GODOT_BIN") or shutil.which("godot4") or "godot"
    output = run(project, [executable, "--headless", "--fixed-fps", "60", "--path", str(project),
                           "--script", "verify.gd", "--quit-after", "3600"])
    require("TIDE_RELAY failures=0" in output and "ERROR:" not in output, output[-1000:])
    return "pickup, return, pause, touch, timeout, fall and retry"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--report", type=Path, help="New JSON report path")
    args = parser.parse_args()
    results = {}
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        checks = {"structure": structure, **{s.name: (lambda s=s: suite(s)) for s in SKILLS},
                  "demos_and_install": lambda: demos(folder),
                  "profile_to_zip": lambda: module_check(folder),
                  "browser_to_analyzer": lambda: routes(folder),
                  "godot_gameplay": lambda: game(folder)}
        for name, check in checks.items():
            try:
                results[name] = {"ok": True, "result": check()}
            except (OSError, ValueError, KeyError, subprocess.TimeoutExpired, zipfile.BadZipFile) as exc:
                results[name] = {"ok": False, "error": str(exc)}
            print(name, results[name], flush=True)
    if args.report:
        with args.report.open("x", encoding="utf-8") as f:
            json.dump(results, f, indent=2)
    return int(not all(item["ok"] for item in results.values()))


if __name__ == "__main__":
    sys.exit(main())
