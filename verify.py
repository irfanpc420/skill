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
        require("## Local exercise" not in content and "**Expected evidence**" not in content,
                "Keep evaluation material outside " + skill.name)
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
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    require(f"{len(SKILLS)} standalone skills" in readme, "Update README count")
    require(f"{len(SKILLS)} skills" in (ROOT / "assets/hub.svg").read_text(encoding="utf-8"),
            "Update banner count")
    for page in ROOT.glob("*.md"):
        for link in re.findall(r"\]\(([^)]+)\)", page.read_text(encoding="utf-8")):
            if not link.startswith(("https://", "http://", "#")):
                target = (ROOT / link.partition("#")[0]).resolve()
                require(target.exists() and target.is_relative_to(ROOT), f"{page} {link}")
    for skill in SKILLS:
        interface = (skill / "agents/openai.yaml").read_text(encoding="utf-8")
        require(all(f"  {key}: " in interface for key in
                    ("display_name", "short_description", "default_prompt")), skill.name)
        require("$" + skill.name + " " in interface, "Wrong invocation in " + skill.name)
        require(f"]({skill.name}/)" in readme, skill.name)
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


def hub_checks(folder):
    cmd = PY + [str(ROOT / "hub.py")]
    items = json.loads(run(folder, cmd + ["list", "--json"]))
    require([r["name"] for r in items] == [s.name for s in SKILLS], "Incomplete catalog")
    for row in items:
        require((ROOT / row["entrypoint"]).is_file(), row["entrypoint"])
        require("usage:" in run(folder, cmd + ["run", row["name"]]).lower(), row["name"])
    place = folder / "batch"
    names = ["android-compose-developer", "android-localization-engineer"]
    run(folder, cmd + ["install", *names, "--to", str(place)])
    require(all((place / name / "SKILL.md").is_file() for name in names), "Batch installation")
    extra = "offline-sync-engineer"
    result = subprocess.run(cmd + ["install", extra, names[0], "--to", str(place)],
                            cwd=folder, capture_output=True, timeout=20)
    require(result.returncode == 2 and not (place / extra).exists(), "Batch conflict")
    return f"{len(items)} entry points, multi-install and conflict preservation"


def pack_checks(folder):
    from hub import catalog, packs
    groups = packs(catalog())
    require(set().union(*groups.values()) == {s.name for s in SKILLS}, "Pack coverage")
    cmd = PY + [str(ROOT / "hub.py")]
    place = folder / "skills with spaces"
    selection = ["--pack", "agents", "--pack", "web", "--to", str(place)]
    expected = set(groups["agents"] + groups["web"])
    plan = run(folder, cmd + ["install", "--dry-run", *selection])
    require(len(plan.splitlines()) == len(expected) and not place.exists(), "Dry run wrote files")
    run(folder, cmd + ["install", *selection])
    rows = json.loads(run(folder, cmd + ["status", *selection]))
    require({row["name"] for row in rows if row["state"] == "current"} == expected, "Pack copy")
    target = place / "llm-cache-engineer"
    (target / ".env").write_text("ignored", encoding="utf-8")
    run(folder, cmd + ["status", *selection])
    (target / "SKILL.md").write_text("edited", encoding="utf-8")
    (target / "LICENSE").unlink()
    (target / "notes.txt").write_text("added", encoding="utf-8")
    changed = subprocess.run(cmd + ["status", "llm-cache-engineer", "canary-release-engineer",
                                    "--to", str(place)], cwd=folder, capture_output=True, timeout=20)
    drift, absent = json.loads(changed.stdout)
    require(changed.returncode == 1 and drift["state"] == "different"
            and drift["changed"] == drift["missing"] == drift["extra"] == 1
            and absent["state"] == "missing", "Local edits or missing installs went unnoticed")
    invalid = subprocess.run(cmd + ["install", "../outside", "--to", str(place)], cwd=folder,
                             capture_output=True, timeout=20)
    require(invalid.returncode == 2, "Unknown skill accepted")
    return f"{len(groups)} packs, preview, overlap, copy, edits and missing files"


def native_inputs(folder):
    cmd = PY + [str(ROOT / "hub.py"), "run"]
    specs = {
        "accessibility-engineer": ["html"],
        "android-localization-engineer": ["base", "translated"],
        "dependency-review-engineer": ["before", "after"],
        "offline-sync-engineer": ["base", "local", "remote"],
        "postgres-query-engineer": ["plan"],
        "frontend-performance-engineer": ["har"]
    }
    specs["android-startup-engineer"] = ["baseline", "candidate"]
    for name, keys in specs.items():
        data = json.loads((ROOT/name/"examples/case.json").read_text(encoding="utf-8"))
        if name == "frontend-performance-engineer":
            data = {"har": {"log": data["log"]}}
        case_path = folder / "local data.json"
        case_path.write_text(json.dumps(data), encoding="utf-8")
        output = json.loads(run(folder, cmd + [name, case_path.name]))
        paths = []
        for key in keys:
            value = data[key]
            path = folder / (key + " input")
            path.write_text(value if isinstance(value, str) else json.dumps(value), encoding="utf-8-sig")
            paths.append(path.name)
        if name == "android-startup-engineer":
            config = {k: v for k, v in data.items() if k not in keys}
            case_path.write_text(json.dumps(config), encoding="utf-8")
            direct = json.loads(run(folder, cmd + [name, case_path.name, "--reports", *paths]))
        else:
            direct = json.loads(run(folder, cmd + [name, "--files", *paths]))
        require(output == direct, "Inconsistent input modes in " + name)
    return f"{len(specs)} native file readers agree with their JSON cases"


def engineering_checks(folder):
    cmd = PY + [str(ROOT / "hub.py"), "run"]

    def read(path):
        return json.loads(path.read_text(encoding="utf-8"))

    def invoke(*args):
        return json.loads(run(folder, cmd + list(args)))

    examples = ROOT / "streaming-tool-engineer/examples"
    private = folder / "local calls.json"
    summary = invoke("streaming-tool-engineer", examples / "stream.sse", "--out", private)
    require(summary == invoke("streaming-tool-engineer", examples / "case.json"), "SSE envelope")
    calls = read(private)[0]["tool_calls"]
    case = read(ROOT / "agent-tool-engineer/examples/case.json")
    case["messages"][1]["tool_calls"] = calls
    for row, call in zip(case["messages"][2:4], reversed(calls)):
        row["tool_call_id"] = call["id"]
    transcript = folder / "assembled transcript.json"
    transcript.write_text(json.dumps(case), encoding="utf-8")
    report = invoke("agent-tool-engineer", transcript)
    require(report["valid"] and report["matched_results"] == 2, "Reassembled tool batch")

    examples = ROOT / "subtitle-timing-engineer/examples"
    output = folder / "aligned captions.srt"
    cues = invoke("subtitle-timing-engineer", examples / "track.srt", "--anchors",
                  examples / "anchors.json", "--out", output)
    project = invoke("video-production-studio", "import-srt",
                     ROOT / "video-production-studio/examples/case.json", output)
    require(len(project["captions"]) == cues["cues"] == 3 and
            project["captions"][0]["start"] == 17, "Subtitle frame conversion")

    examples = ROOT / "android-frame-engineer/examples"
    require(invoke("android-frame-engineer", examples / "frames.txt", "--raw") ==
            invoke("android-frame-engineer", examples / "case.json"), "Raw frame stats")
    asset = read(ROOT / "gltf-performance-engineer/examples/case.json")
    model = folder / "sample scene.gltf"
    model.write_text(json.dumps(asset["asset_data"]), encoding="utf-8")
    result = invoke("gltf-performance-engineer", model, "--max-triangles", "8")
    require(result["over"] == ["triangles"], "Scene geometry")

    destination = folder / "static snapshot"
    public = invoke("offline-web-engineer", ROOT / "offline-web-engineer/examples/case.json",
                    "--out", destination)
    require(set(p.name for p in destination.iterdir()) == set(public["cached"]) | {"sw.js"},
            "Unexpected public snapshot contents")
    return "SSE to transcript, SRT to video, Android dump, glTF and public shell"


def exercises(folder):
    cmd = PY + [str(ROOT / "hub.py"), "drill"]
    tasks = json.loads(run(folder, cmd + ["--all", "--json"]))
    expected = [s.name for s in SKILLS]
    require([r["name"] for r in tasks] == expected, "Incomplete drill selection")
    require(all(set(r) == {"name", "prompt"} and "$" + r["name"] + "." in r["prompt"]
                for r in tasks), "Unexpected answer or missing invocation")
    rows = json.loads(run(folder, cmd + ["--all", "--answers", "--check", "--json"]))
    require([r["name"] for r in rows] == expected, "Missing installations")
    require(len({r["expected"] for r in rows}) == len(rows), "Repeated exercise criteria")
    require(all(r["fixture_tests"]["passed"] for r in rows), "Regression in a copied package")
    selected = json.loads(run(folder, cmd + ["--pack", "agents", "--pack", "web", "--json"]))
    require(sum(r["name"] == "browser-interaction-engineer" for r in selected) == 1,
            "Duplicate pack exercise")
    total = sum(r["fixture_tests"]["count"] for r in rows)
    return f"{len(rows)} prompts, {total} regression tests repeated in fresh installs"


def release_scenarios(folder):
    cmd = PY + [str(ROOT / "hub.py"), "run"]

    def evaluate(name, **updates):
        data = json.loads((ROOT / name / "examples/case.json").read_text(encoding="utf-8"))
        path = folder / "scenario input.json"
        path.write_text(json.dumps({**data, **updates}), encoding="utf-8")
        return json.loads(run(folder, cmd + [name, path]))

    reuse = evaluate("llm-cache-engineer")["total"]
    require(reuse["reuse_bounds"] == [1600/5900, 3100/5900], "Unknown cache telemetry")
    retrieval = evaluate("retrieval-evaluation-engineer")
    pairs = {side: {q["id"]: q[metric]["ndcg"] for q in retrieval["queries"]}
             for side, metric in (("baseline", "before"), ("candidate", "after"))}
    verdict = evaluate("ai-evaluation-engineer", **pairs, critical=["cancel"], slices={}, min_slice_delta={})
    require(verdict["critical_failures"] == ["cancel"] and verdict["decision"] == "block",
            "Lost result hidden by constant mean")
    startup = evaluate("android-startup-engineer", max_increase_ms=50, max_p90_increase_ms=39)
    require(startup["breaches"] == ["p90"] and startup["verdict"] == "regressed", "Slow tail")
    matrix = evaluate("test-automation-engineer", strength=3)
    require(matrix["strength"] == 3 and matrix["interactions"] > matrix["pairs"], "Triple matrix")
    return "Cache bounds, retrieval to release decision, Android tail and three-way matrix"


def office_checks(folder):
    from office import verify_data
    from docx import Document
    from openpyxl import load_workbook
    from pptx import Presentation

    location = folder / "office checks"
    cmd = PY + [str(ROOT / "office.py"), "--out", str(location)]
    report = json.loads(run(folder, cmd))
    require(report["controls"]["Review!D4"] == -2025 and report["period_values_matched"],
            "Office totals differ")
    require(sum(report["workbook"]["formulas"].values()) == 65 and report["deck"]["slides"] == 4,
            "Expected four slides and 65 formulas")
    require(subprocess.run(cmd, cwd=folder, capture_output=True, timeout=15).returncode != 0,
            "Existing Office folder overwritten")
    for name, loader, change in (
        ("memo.docx", Document, lambda doc: setattr(doc.tables[0].cell(1,1), "text", "123")),
        ("review.pptx", Presentation, lambda ppt: setattr(
            next(s.table for s in ppt.slides[2].shapes if s.has_table).cell(1,1), "text", "321")),
        ("model.xlsx", load_workbook, lambda book: setattr(book["Model"]["G4"], "value", 999)),
    ):
        path = location/name
        original = path.read_bytes()
        obj = loader(path)
        change(obj)
        obj.save(path)
        try:
            verify_data(location)
        except ValueError:
            path.write_bytes(original)
        else:
            raise ValueError(f"Edited {name} went unnoticed")
    verify_data(location)
    for name, file in (("power-query-engineer", "combine.pq"),
                       ("excel-reconciliation-engineer", "ledger.xlsx"),
                       ("word-template-engineer", "letter.docx")):
        run(folder, PY + [str(ROOT / "hub.py"), "run", name, ROOT/name/"examples/case.json",
                          "--out", location/file])
    require("Table.Distinct" in (location/"combine.pq").read_text(encoding="utf-8"), "M key guard")
    require(load_workbook(location/"ledger.xlsx")["Full ledger"]["A4"].value == "001", "Ledger ID")
    require("0007" in Document(location/"letter.docx").paragraphs[0].text, "Template lost zeroes")
    return "Office pack, cross-file totals and rejection of three independent edits"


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
    cmd = PY + ["hub.py", "run"]
    a11y = json.loads(run(ROOT, cmd + ["accessibility-engineer", "--files", str(WEB/"examples/form.html")]))
    require(not a11y["issues"] and a11y["references"] == 2, "Form references")
    for r in rows:
        file = folder / "ui" / (r["viewport"] + ".metrics.json")
        report = json.loads(run(RE, PY + ["scripts/analyze.py", "har", str(file)]))
        perf = json.loads(run(ROOT, cmd + ["frontend-performance-engineer", "--files", str(file)]))
        require(perf["buckets"]["total"]["requests"] == r["finished_requests"], "HAR counts")
        require(r["passed"] and report["input"]["facts"]["entries"] == r["finished_requests"]
                and r["finished_requests"] >= 2, "Incomplete navigation or measurement")
    return "three rendered journeys, accessibility references and two independent HAR readers"


def game(folder):
    project = folder / "tide-relay"
    shutil.copytree(GAME / "starter/tide-relay", project, ignore=shutil.ignore_patterns(".godot"))
    executable = os.environ.get("GODOT_BIN") or shutil.which("godot4") or "godot"
    output = run(project, [executable, "--headless", "--fixed-fps", "60", "--path", str(project),
                           "--script", "verify.gd", "--quit-after", "3600"])
    require("TIDE_RELAY failures=0" in output and "ERROR:" not in output, output[-1000:])
    return "pickup, return, pause, touch, timeout, fall and retry"


def diagnostics(folder):
    expected = {
        "agent-recovery-engineer": "policies", "agent-tool-engineer": "tools",
        "android-frame-engineer": "dump", "android-startup-engineer": "baseline",
        "browser-interaction-engineer": "steps", "canary-release-engineer": "policy",
        "excel-formula-auditor": "rows", "excel-model-studio": "price",
        "excel-reconciliation-engineer": "tolerance", "gltf-performance-engineer": "asset",
        "llm-cache-engineer": "usage", "mcp-server-developer": "requests",
        "offline-web-engineer": "public", "power-query-engineer": "files",
        "powerpoint-layout-auditor": "boxes", "powerpoint-story-studio": "title",
        "retrieval-evaluation-engineer": "documents", "streaming-tool-engineer": "sse",
        "subtitle-timing-engineer": "srt", "word-report-studio": "title",
        "word-template-engineer": "values",
    }
    directory = folder / "diagnostics"
    directory.mkdir()
    source = directory / "case.json"
    (directory / "form.html").write_text("<title>Invalid input</title>", encoding="utf-8")

    def reject(name, message, *args):
        result = subprocess.run(PY + [str(ROOT/name/"scripts/tool.py"), str(source), *args],
                                cwd=directory, capture_output=True, text=True, timeout=20)
        require(result.returncode == 2 and message in result.stderr and not result.stdout
                and "Traceback" not in result.stderr and "PRIVATE_MARKER" not in result.stderr,
                f"{name} diagnostic failed: {result.stderr[-280:]}")

    source.write_text('{"unrelated":"PRIVATE_MARKER"}', encoding="utf-8")
    for name, key in expected.items():
        reject(name, f"Missing key '{key}'")
    source.write_text("---PROFILEDATA---\nFlags,Vsync\n0,100\n---PROFILEDATA---\n", encoding="utf-8")
    reject("android-frame-engineer", "Missing framestats columns in block 1: FrameCompleted, IntendedVsync", "--raw")
    source.write_text('{"usage":{"prompt_tokens":-1}}', encoding="utf-8")
    reject("llm-cache-engineer", "Expected a nonnegative token count")
    source.write_text('{"sse":"data: PRIVATE_MARKER"}', encoding="utf-8")
    reject("streaming-tool-engineer", "Unterminated SSE event")
    return f"{len(expected)} missing keys, frame header, token count and truncated SSE"


def inspection_checks(folder):
    from evaluation.invocations import CASES, accepted, fixture
    from evaluation.probe import HERE, digest

    root = folder / "input files"
    root.mkdir()
    cmd = PY + [str(ROOT / "hub.py"), "inspect"]
    saved = json.loads((HERE/"invocations.json").read_text(encoding="utf-8"))
    require(len(saved["rows"]) == len(CASES), "Missing invocation results")
    for case, row in zip(CASES, saved["rows"]):
        name, _, filename, example, args, path, expected = case
        require(name == row["skill"] and digest(ROOT/name/"SKILL.md") == row["guide_sha256"],
                "Invocation guide mismatch")
        for condition in ("without", "with"):
            trial = row[condition]
            valid = accepted(trial["arguments"], args)
            require(valid == trial["accepted"] and trial["verified"] == (expected if valid else None),
                    "Recorded argument score mismatch")
        target = root / filename
        fixture(target, ROOT/name, example)
        flags = ["--hz", "120"] if filename == "scroll.log" else []
        result = subprocess.run(cmd + [filename, *flags], cwd=root, capture_output=True,
                                text=True, timeout=30)
        require(result.returncode == 0 and result.stderr.strip() == "Using " + name, result.stderr)
        value = json.loads(result.stdout)
        for key in path:
            value = value[key]
        require(value == expected, "Incorrect output for " + name)

    for text, flags, hint in [
        ('{"dump":"x","policies":[]}', [], "Ambiguous"),
        ('{"unknown":true}', [], "unknown"),
        ('{"usage":{},"usage":{}}', [], "Duplicate"),
        ('{"usage":{}}', ["--hz", "90"], "only for frames"),
        ('---PROFILEDATA---\n', [], "Supply --hz"),
    ]:
        (root / "bad.json").write_text(text, encoding="utf-8")
        error = subprocess.run(cmd + ["bad.json", *flags], cwd=root, capture_output=True,
                               text=True, timeout=20)
        require(error.returncode == 2 and hint in error.stderr and not error.stdout
                and "Using " not in error.stderr, "Unexpected tool dispatch")
    return "Five fixed routes verified on the same inputs, five invalid requests declined"


def probe_integrity():
    from evaluation.probe import HERE, digest, summarize, trials
    data = json.loads((HERE / "results.json").read_text(encoding="utf-8"))
    path = HERE / "cases.json"
    tasks = json.loads(path.read_text(encoding="utf-8"))
    require(digest(path) == data["cases_sha256"], "Update probe after case edits")
    require(data["guides"] == {name: digest(ROOT/name/"SKILL.md") for name in tasks},
            "Rerun probe for changed instructions")
    rows = data["rows"]
    expected = [(name, n, answer) for name, n, _, _, answer in trials(tasks)]
    require([(r["skill"], r["item"], r["correct"]) for r in rows] == expected, "Probe coverage")
    require(all(r[a] in list("ABC") for r in rows for a in ("with", "without")), "Missing answer")
    require(summarize(rows) == data["summary"], "Check score calculation")
    import hashlib
    first = json.loads((HERE / "first.json").read_text(encoding="utf-8"))
    guides = json.loads((HERE / "first-guides.json").read_text(encoding="utf-8"))
    require(first["guides"] == {k: hashlib.sha256(s.encode()).hexdigest() for k, s in guides.items()},
            "Initial guide snapshot mismatch")
    require(first["cases_sha256"] == data["cases_sha256"] and first["model_sha256"] == data["model_sha256"]
            and summarize(first["rows"]) == first["summary"], "Initial probe mismatch")
    require([(r["skill"], r["item"], r["correct"], r["without"]) for r in rows] ==
            [(r["skill"], r["item"], r["correct"], r["without"]) for r in first["rows"]],
            "Unequal probe controls")
    return f"{len(rows)} recorded pairs checked for provenance and scoring, no model inference"


def command_checks(folder):
    from hub import bind, entrypoint, EXPORT_KEYS, inspection
    checks = set()
    for skill in SKILLS:
        meta = json.loads((skill/"agents/commands.json").read_text(encoding="utf-8"))
        outputs = folder/"journey binding" if skill == WEB else None
        plan = bind(skill, output=outputs)
        require(meta["skill"] == skill.name and skill/meta["script"] == entrypoint(skill), skill.name)
        require(plan["check"] and plan["check"] not in checks, "Missing distinct check " + skill.name)
        checks.add(plan["check"])
        require(len(meta["inputs"]) == len(set(meta["inputs"])) == len(meta["examples"]), skill.name)
        for slot, path in zip(meta["inputs"],meta["examples"]):
            require(meta["arguments"].count("{"+slot+"}") == 1 and str(skill/path) in plan["argv"],
                    "Unbound input "+slot+" in "+skill.name)
        run(Path(plan["cwd"]), plan["argv"])
    # The file name must stay one literal argument on every platform.
    file = folder / "-two words & echo.json"
    file.write_text('{"usage":{"prompt_tokens":200}}',encoding="utf-8")
    cli = PY + [str(ROOT/"hub.py"),"bind","llm-cache-engineer"]
    bound = json.loads(run(folder, cli + ["--",file.name]))
    require(not bound["example"] and bound["argv"][-1] == str(file.resolve()),"Unbound local path")
    for invalid in (["missing"],[file.name,file.name],[file.name,"--out","unused"]):
        proc = subprocess.run(cli+invalid,cwd=folder,capture_output=True,timeout=20)
        require(proc.returncode==2 and not proc.stdout,"Bad binding accepted")
    for name in [*EXPORT_KEYS,"agent-tool-engineer"]:
        source = ROOT/name/"examples/case.json"
        require(inspection(source)[0]==name, "Bad route for "+name)
        direct = json.loads(run(ROOT,PY+["hub.py","run",name,str(source)]))
        routed = subprocess.run(PY+[str(ROOT/"hub.py"),"inspect",str(source)],cwd=folder,
                                text=True,capture_output=True,timeout=20)
        require(routed.returncode==0 and routed.stderr.strip()=="Using "+name and
                json.loads(routed.stdout)==direct, "Inspection mismatch "+name)
    return f"{len(checks)} example bindings ran, {len(EXPORT_KEYS)+1} additional saved-file routes matched"


def reliability_probes():
    import hashlib
    from evaluation.probe import HERE, digest, summarize, trials
    cases = HERE/"reliability-cases.json"
    tasks = json.loads(cases.read_text(encoding="utf-8"))
    initial = json.loads((HERE/"reliability-drafts.json").read_text(encoding="utf-8"))
    controls = []
    expected = [(k, i, answer) for k, i, _, _, answer in trials(tasks)]
    for first, file in ((True,"reliability-first.json"),(False,"reliability-results.json")):
        data = json.loads((HERE/file).read_text(encoding="utf-8"))
        guides = {k:hashlib.sha256(initial[k].encode()).hexdigest() if first
                  else digest(ROOT/k/"SKILL.md") for k in tasks}
        require(data["guides"]==guides and data["cases_sha256"]==digest(cases),file)
        rows = data["rows"]
        require(all(row[key] in ("A","B","C") for row in rows for key in ("without","with")),file)
        require([(r["skill"],r["item"],r["correct"]) for r in rows]==expected and
                summarize(rows)==data["summary"],file)
        controls.append((data["model_sha256"],[r["without"] for r in rows]))
    require(controls[0]==controls[1], "Nonmatching reliability controls")
    return f"{len(tasks)} skills, {len(expected)} paired orders, two recorded guide versions"


def main():
    from analytics_checks import run as analytics_checks
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--report", type=Path, help="New JSON report path")
    args = parser.parse_args()
    results = {}
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        checks = {"structure": structure, **{s.name: (lambda s=s: suite(s)) for s in SKILLS},
                  "demos_and_install": lambda: demos(folder),
                  "hub_commands": lambda: hub_checks(folder),
                  "packs": lambda: pack_checks(folder),
                  "exercises": lambda: exercises(folder),
                  "release_scenarios": lambda: release_scenarios(folder),
                  "diagnostics": lambda: diagnostics(folder),
                  "probe_integrity": probe_integrity,
                  "command_checks": lambda: command_checks(folder),
                  "reliability_probes": reliability_probes,
                  "inspection": lambda: inspection_checks(folder),
                  "office": lambda: office_checks(folder),
                  "analytics": lambda: analytics_checks(folder),
                  "engineering": lambda: engineering_checks(folder),
                  "native_inputs": lambda: native_inputs(folder),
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
