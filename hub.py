"""Find, try and install individual developer skills from a trusted local checkout."""
import argparse
import filecmp
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parent


ENTRYPOINTS = {
    "android-root-guide": "preflight.py",
    "android-3d-game-developer": "frame_budget.py",
    "rooted-android-driver-engineer": "profile.py",
    "senior-web-developer": "journey.py",
    "web-android-reverse-engineering": "analyze.py",
}


def entrypoint(skill):
    return skill / "scripts" / ENTRYPOINTS.get(skill.name, "tool.py")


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


IGNORE = shutil.ignore_patterns(".git", ".godot", "__pycache__", "*.pyc", ".venv",
                                ".env", ".env.*", ".DS_Store")


def packs(names):
    groups = json.loads((ROOT / "packs.json").read_text(encoding="utf-8"))
    for key, members in groups.items():
        if (not isinstance(members, list) or not members or len(set(members)) != len(members)
                or set(members) - names.keys()):
            raise ValueError(f"Check pack {key}")
    return groups


def inventory(folder):
    files = {}
    for item in folder.iterdir():
        if IGNORE(folder, [item.name]):
            continue
        if item.is_symlink():
            raise ValueError("Refusing to follow a link")
        if item.is_dir():
            for rel, child in inventory(item).items():
                files[Path(item.name) / rel] = child
        elif item.is_file():
            files[Path(item.name)] = item
        else:
            raise ValueError("Unexpected special file")
    return files


def status(source, directory):
    target = directory.expanduser() / source.name
    if target.is_symlink():
        raise ValueError("Refusing to follow a linked installation")
    if not target.exists():
        return {"name": source.name, "state": "missing"}
    expected, actual = inventory(source), inventory(target)
    changed = [p for p in expected.keys() & actual.keys()
               if not filecmp.cmp(expected[p], actual[p], shallow=False)]
    missing = expected.keys() - actual.keys()
    extra = actual.keys() - expected.keys()
    return dict(name=source.name, state="different" if changed or missing or extra else "current",
                changed=len(changed), missing=len(missing), extra=len(extra))


def destination(source, directory):
    target = directory.expanduser().resolve() / source.name
    if target.is_relative_to(source.resolve()):
        raise ValueError("Choose a destination outside the source skill")
    if any(p.is_symlink() for p in source.rglob("*")):
        raise ValueError("Symlink in source tree")
    if target.exists() or target.is_symlink():
        raise ValueError(f"Preserving existing installation at {target}")
    return target


def install(source, directory):
    target = destination(source, directory)
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copytree(source, target, ignore=IGNORE)
    return target


def drill(source, answers=False, check=False):
    """Read an exercise without importing skill code. Optionally test a fresh install."""
    guide = (ROOT / "EXERCISES.md").read_text(encoding="utf-8")
    heading = f"]({source.name}/SKILL.md)\n"
    if guide.count(heading) != 1:
        raise ValueError(f"Missing or duplicate exercise for {source.name}")
    block = guide.partition(heading)[2].partition("\n## ")[0]
    task, marker, evidence = block.partition("\n**Expected evidence** · ")
    evidence = evidence.partition("\n\n[Decision tests]")[0]
    if not marker or not task.strip() or not evidence.strip():
        raise ValueError(f"Incomplete exercise in {source.name}")
    row = dict(name=source.name, prompt=f"Use ${source.name}. Work on a disposable copy of the "
               f"local examples. {task.strip()} Report the command, observed result and limitations.")
    if answers:
        row["expected"] = evidence.strip()
    if check:
        with tempfile.TemporaryDirectory() as tmp:
            installed = install(source, Path(tmp))
            cmd = [sys.executable, "-B", "-m", "unittest", "discover",
                   "-s", "tests", "-p", "test_decision.py"]
            try:
                result = subprocess.run(cmd, cwd=installed, timeout=90, capture_output=True,
                                        text=True, encoding="utf-8", errors="replace")
                match = re.search(r"Ran (\d+) tests?", result.stderr)
                count = int(match[1]) if match else 0
                passed = result.returncode == 0 and count >= 2 and result.stderr.strip().endswith("OK")
                row["fixture_tests"] = dict(passed=passed, count=count)
            except subprocess.TimeoutExpired:
                row["fixture_tests"] = dict(passed=False, error="timeout")
    return row


EXPORT_KEYS = {
    "agent-routing-engineer": "route_cases",
    "effect-journal-auditor": "journal_events",
    "telegram-delivery-engineer": "telegram_batch",
    "markdown-fidelity-engineer": "literal_checks",
    "context-budget-engineer": "context_blocks",
    "multi-agent-scheduler": "agent_jobs",
    "model-routing-analyst": "model_runs",
    "schema-drift-engineer": "prior_rows",
    "scd-history-engineer": "versions",
    "data-lineage-engineer": "datasets",
    "inventory-ledger-auditor": "opening_stock",
    "forecast-backtest-analyst": "forecast_rows",
    "http-retry-engineer": "retry_attempts",
    "rate-limit-engineer": "global_bucket",
    "webhook-delivery-auditor": "webhook_events",
    "pagination-contract-engineer": "cursor_pages",
    "connection-pool-engineer": "checkout_trace",
    "redirect-map-engineer": "redirects",
    "web-vitals-analyst": "vital_samples",
    "responsive-layout-engineer": "layout_samples",
    "keyboard-focus-engineer": "focus_order",
    "localization-catalog-engineer": "source_strings",
    "flaky-test-analyst": "test_attempts",
    "artifact-reproducibility-engineer": "build_a",
    "migration-rollout-engineer": "rollout_stages",
    "feature-flag-engineer": "flag_stages",
    "backup-restore-auditor": "backup_chain"
}


def inspection(path, hz=None):
    """Map a small offline export to one of the fixed, local, non-dispatching CLIs."""
    if not path.is_file() or path.stat().st_size > 32 * 1024 * 1024:
        raise ValueError("Choose a regular input file up to 32 MiB")
    path = path.resolve()
    text = path.read_text(encoding="utf-8-sig")
    extra = []
    if path.suffix == ".sse":
        name = "streaming-tool-engineer"
        if not any(line.startswith("data:") for line in text.splitlines()):
            raise ValueError("Expected data: records in the SSE file")
    elif not text.lstrip().startswith(("{", "[")) and "---PROFILEDATA---" in text.splitlines():
        name = "android-frame-engineer"
        extra = ["--raw"]
        if hz is None:
            raise ValueError("Supply --hz with the captured display rate for raw frames")
    else:
        def distinct(pairs):
            obj = dict(pairs)
            if len(obj) != len(pairs):
                raise ValueError("Duplicate JSON key. Remove the ambiguity before inspection")
            return obj

        data = json.loads(text, object_pairs_hook=distinct)
        if not isinstance(data, dict):
            raise ValueError("Expected a JSON object")
        matches = {
            "api-contract-engineer": all(isinstance(data.get(k), dict) and "openapi" in data[k]
                                         for k in ("before", "after")),
            "agent-tool-engineer": "tools" in data and "messages" in data,
            **{name: key in data for name, key in EXPORT_KEYS.items()},
            "agent-recovery-engineer": "policies" in data,
            "llm-cache-engineer": "usage" in data or "responses" in data,
            "streaming-tool-engineer": "sse" in data,
            "android-frame-engineer": "dump" in data,
        }
        candidates = [key for key, matched in matches.items() if matched]
        if len(candidates) != 1:
            raise ValueError("Ambiguous or unknown export. Use hub.py run NAME with an explicit input")
        name = candidates[0]
        if name == "android-frame-engineer" and hz is None and "hz" not in data:
            raise ValueError("Supply --hz or set hz in the JSON capture")
    if hz is not None:
        if name != "android-frame-engineer" or not 1 <= hz <= 360:
            raise ValueError("Use --hz only for frames with a rate from 1 to 360")
        extra.extend(["--hz", str(hz)])
    return name, [str(path), *extra]


def bind(skill, files=(), output=None):
    """Return a process plan only. No input contents become command options."""
    plan = json.loads((skill / "agents" / "commands.json").read_text(encoding="utf-8"))
    slots = plan["inputs"]
    if files and len(files) != len(slots):
        raise ValueError("Supply these files in order: " + ", ".join(slots))
    examples = [skill / path for path in plan["examples"]]
    if len(examples) != len(slots):
        raise ValueError("Incomplete example mapping")
    values = {}
    for key, path in zip(slots, files or examples):
        path = path.expanduser().resolve(strict=True)
        if not path.is_file():
            raise ValueError("Expected a regular file for " + key)
        values["{" + key + "}"] = str(path)
    if "{output}" in plan["arguments"]:
        if output is None or output.expanduser().exists() or output.expanduser().is_symlink():
            raise ValueError("Supply --out with a new directory")
        values["{output}"] = str(output.expanduser().resolve())
    elif output is not None:
        raise ValueError("This binding does not take --out")
    script = entrypoint(skill)
    if not script.is_file() or script.is_symlink() or not script.resolve().is_relative_to(skill.resolve()):
        raise ValueError("Invalid entrypoint")
    argv = [sys.executable, "-B", str(script.resolve())]
    for arg in plan["arguments"]:
        argv.append(values[arg] if arg.startswith("{") else arg)
    return dict(skill=skill.name, cwd=str(skill.resolve()), argv=argv, example=not files,
                inputs=slots, check=plan["check"])


def main():
    names = catalog()
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="action", required=True)
    listing = commands.add_parser("list", help="Search names and descriptions")
    listing.add_argument("keywords", nargs="*")
    listing.add_argument("--json", action="store_true", help="Print a machine-readable catalog")
    binding = commands.add_parser("bind", help="Resolve a local input to argv without executing it")
    binding.add_argument("skill", choices=names)
    binding.add_argument("files", nargs="*", type=Path)
    binding.add_argument("--out", type=Path, help="New browser journey output directory")
    inspect = commands.add_parser("inspect", help="Choose a local analysis tool from a saved export")
    inspect.add_argument("file", type=Path)
    inspect.add_argument("--hz", type=float, help="Actual display rate for Android frames")
    runner = commands.add_parser("run", help="Run a packaged tool on your own files")
    runner.add_argument("skill", choices=names)
    runner.add_argument("args", nargs=argparse.REMAINDER, help="Arguments for the skill tool")
    groups = packs(names)
    commands.add_parser("packs", help="Show task-based groups")
    practice = commands.add_parser("drill", help="Print practice tasks and optionally test fresh copies")
    practice.add_argument("skill", nargs="*")
    practice.add_argument("--pack", action="append", choices=groups, default=[])
    practice.add_argument("--all", action="store_true", help="Include every skill")
    practice.add_argument("--answers", action="store_true", help="Include the assessment criteria")
    practice.add_argument("--check", action="store_true", help="Run local regression tests in fresh installs")
    practice.add_argument("--json", action="store_true")
    for action in ("test", "demo"):
        commands.add_parser(action).add_argument("skill", choices=names)
    for action in ("install", "status"):
        sub = commands.add_parser(action)
        sub.add_argument("skill", nargs="*", help="Skill names")
        sub.add_argument("--pack", action="append", choices=groups, default=[])
        sub.add_argument("--to", type=Path, required=True, help="Parent skills folder")
        if action == "install":
            sub.add_argument("--dry-run", action="store_true", help="Check paths without copying")
    args = parser.parse_args()
    if args.action == "bind":
        try:
            print(json.dumps(bind(ROOT / args.skill, args.files, args.out), indent=2))
        except (OSError, ValueError, KeyError, TypeError) as exc:
            parser.error(str(exc))
        return 0
    if args.action == "inspect":
        try:
            name, inputs = inspection(args.file, args.hz)
        except (OSError, ValueError, RecursionError) as exc:
            parser.error(str(exc))
        if name not in names:
            parser.error("Missing package " + name)
        print("Using " + name, file=sys.stderr)
        return subprocess.run([sys.executable, "-B", str(entrypoint(ROOT / name)), *inputs]).returncode
    if args.action == "drill":
        wanted = args.skill + [name for key in args.pack for name in groups[key]]
        if args.all:
            wanted.extend(names)
        if not wanted or set(wanted) - names.keys():
            parser.error("Specify skill names, --pack or --all")
        try:
            rows = [drill(ROOT / k, args.answers, args.check) for k in dict.fromkeys(wanted)]
        except (OSError, ValueError) as exc:
            parser.error(str(exc))
        if args.json:
            print(json.dumps(rows, indent=2))
        else:
            for row in rows:
                print(row["prompt"])
                if args.answers:
                    print("Expected evidence ·", row["expected"])
                if args.check:
                    ok = row["fixture_tests"]["passed"]
                    print("Fixture tests passed" if ok else "Check failed. Run hub.py test " + row["name"])
                print()
        return int(args.check and any(not r["fixture_tests"]["passed"] for r in rows))
    if args.action == "packs":
        for key, members in groups.items():
            print(f"{key:<12} {' '.join(members)}")
        return 0
    if args.action == "list":
        rows = [{"name": name, "description": desc,
                 "entrypoint": entrypoint(ROOT / name).relative_to(ROOT).as_posix()}
                for name, desc in names.items()
                if all(term.casefold() in (name + " " + desc).casefold() for term in args.keywords)]
        if args.json:
            print(json.dumps(rows, indent=2))
        else:
            for row in rows:
                print(f"{row['name']:<34} {row['description']}")
        return 0
    if args.action in ("install", "status"):
        wanted = args.skill + [name for key in args.pack for name in groups[key]]
        if not wanted and args.action == "status":
            wanted = list(names)
        if not wanted or set(wanted) - names.keys():
            parser.error("Specify known skills or --pack NAME")
        try:
            selected = [ROOT / name for name in dict.fromkeys(wanted)]
            if args.action == "status":
                rows = [status(source, args.to) for source in selected]
                print(json.dumps(rows, indent=2))
                return int(any(row["state"] != "current" for row in rows))
            # Check every known conflict before copying the first folder.
            for source in selected:
                destination(source, args.to)
            for source in selected:
                print(destination(source, args.to) if args.dry_run else install(source, args.to))
        except (OSError, ValueError) as exc:
            parser.error(str(exc))
        return 0
    skill = ROOT / args.skill
    if args.action == "run":
        tool = entrypoint(skill)
        if tool.is_symlink() or not tool.is_file() or not tool.resolve().is_relative_to(skill):
            parser.error("Missing or invalid packaged tool")
        # Resolve user arguments in the caller's working directory, without a shell.
        return subprocess.run([sys.executable, "-B", str(tool), *(args.args or ["--help"])]).returncode
    if args.action == "test":
        cmd = ["-m", "unittest", "discover", "-s", "tests", "-v"]
    else:
        commands = {
            "video-production-studio": ["scripts/tool.py", "plan", "examples/case.json"],
            "android-root-guide":["scripts/preflight.py", "--compare", "examples/adb.json", "examples/fastboot.json"],
            "android-3d-game-developer":["scripts/frame_budget.py","examples/frames.csv"],
            "rooted-android-driver-engineer":["scripts/profile.py", "examples/gaming.json", "--summarize", "examples/samples.csv"],
            "senior-web-developer":["-m","unittest","discover","-s","tests","-p","test_reservations.py"],
            "web-android-reverse-engineering":["scripts/analyze.py","har","examples/before.har","--compare","examples/after.har"],
        }
        cmd = commands.get(args.skill, ["scripts/tool.py","examples/case.json"])
    return subprocess.run([sys.executable, "-B", *cmd], cwd=skill).returncode


if __name__ == "__main__":
    sys.exit(main())
