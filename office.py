"""Build and cross-check an editable Office review from a model and approved commentary."""
import argparse
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

from docx import Document
from openpyxl import load_workbook
from pptx import Presentation

ROOT = Path(__file__).resolve().parent
MODEL = ROOT / "excel-model-studio/examples/case.json"
COMMENTARY = ROOT / "powerpoint-story-studio/examples/commentary.json"


def require(ok, message):
    if not ok:
        raise ValueError(message)


def invoke(name, *args):
    cmd = [sys.executable, "-B", str(ROOT / name / "scripts/tool.py"), *args]
    result = subprocess.run(cmd, text=True, capture_output=True, timeout=90)
    require(result.returncode == 0, f"Check inputs and dependencies for {name}")
    return json.loads(result.stdout)


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def write(path, value):
    path.write_text(json.dumps(value, indent=2, allow_nan=False)+"\n", encoding="utf-8")


def verify_data(folder):
    """Compare the saved package contents instead of trusting generator return values."""
    periods = read(folder / "brief.json")["periods"]
    labels = [p["label"] for p in periods]
    series = [[p[k] for p in periods] for k in ("forecast", "plan")]
    forecast, plan = map(sum, series)
    variance = forecast - plan
    expected = [[label, f"{a:,}", f"{b:,}", f"{a-b:+,}"] for label, a, b in zip(labels, *series)]
    summary = ["Total", f"{forecast:,}", f"{plan:,}", f"{variance:+,}"]
    book = load_workbook(folder / "model.xlsx", data_only=True)
    for i, (label, a, b) in enumerate(zip(labels, *series), 4):
        require([book["Model"][f"{c}{i}"].value for c in "AGHI"] == [label, a, b, a-b],
                f"Model differs from brief at row {i}")
    controls = {"Review!B4": forecast, "Review!C4": plan, "Review!D4": variance,
                "Review!E4": "OK", "Sensitivity!C5": forecast}
    for ref, value in controls.items():
        sheet, cell = ref.split("!")
        require(book[sheet][cell].value == value, "Model control mismatch at "+ref)
    doc = Document(folder / "memo.docx")
    table, = [t for t in doc.tables if len(t.columns) == 4]
    actual = [[c.text for c in row.cells] for row in table.rows][1:]
    require(actual == expected + [summary], "Word period or total mismatch")
    deck = Presentation(folder / "review.pptx")
    shapes = [shape for slide in deck.slides for shape in slide.shapes]
    chart, = [shape.chart for shape in shapes if shape.has_chart]
    require([c.label for c in chart.plots[0].categories] == labels, "PowerPoint label mismatch")
    require([list(s.values) for s in chart.series] == series, "PowerPoint series mismatch")
    actual = []
    for shape in shapes:
        if shape.has_table and len(shape.table.columns) == 4:
            actual.extend([[c.text for c in row.cells] for row in shape.table.rows][1:])
    require(actual == expected, "PowerPoint detail mismatch")
    return controls


def render(folder, profile):
    binary = shutil.which("soffice") or shutil.which("libreoffice")
    require(binary, "LibreOffice is required for --render")
    profile.mkdir()
    base = [binary, "-env:UserInstallation="+profile.resolve().as_uri(), "--headless", "--convert-to"]
    recalc = profile.parent / "recalculated"
    recalc.mkdir()
    pdf = folder / "pdf"
    pdf.mkdir()
    for kind, dest, files in [("xlsx", recalc, ["model.xlsx"]),
                              ("pdf", pdf, ["model.xlsx", "memo.docx", "review.pptx"])]:
        result = subprocess.run([*base, kind, "--outdir", dest, *files], cwd=folder,
                                timeout=120, capture_output=True)
        require(result.returncode == 0, "Conversion failed")
        for file in files:
            target = dest / Path(file).with_suffix("."+kind)
            require(target.is_file() and target.stat().st_size, "Missing conversion")
    before, after = [load_workbook(p / "model.xlsx", data_only=True) for p in (folder, recalc)]
    formulas = load_workbook(folder / "model.xlsx")
    count = 0
    for sheet in formulas:
        for row in sheet:
            for cell in row:
                if cell.data_type != "f":
                    continue
                count += 1
                a, b = [w[sheet.title][cell.coordinate].value for w in (before, after)]
                require(a == b or (isinstance(a, float) and isinstance(b, (int, float))
                                   and abs(a-b) < 1e-7), f"Recalculation mismatch {sheet.title}!{cell.coordinate}")
    return count


def build(model, commentary, out, previews=False):
    require(not out.exists() and not out.is_symlink(), "Use a fresh destination")
    out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=out.parent) as tmp:
        folder = Path(tmp) / "review"
        folder.mkdir()
        brief = folder / "brief.json"
        invoke("excel-model-studio", model, "--out", folder / "model.xlsx", "--brief", brief)
        for name, file in [("word-report-studio", "memo.docx"), ("powerpoint-story-studio", "review.pptx")]:
            invoke(name, commentary, "--brief", brief, "--out", folder / file)
        controls = verify_data(folder)
        end = 3+len(read(brief)["periods"])
        rules = folder / "rules.json"
        write(rules, dict(fills=[f"Model!{c}4:{c}{end}" for c in "DEFGHI"], controls=controls, min_pt=12))
        audit = invoke("excel-formula-auditor", rules, "--file", folder / "model.xlsx")
        layout = invoke("powerpoint-layout-auditor", rules, "--file", folder / "review.pptx")
        require(not audit["review"] and not layout["findings"] and not layout["missing_notes"],
                "Review workbook or deck findings")
        report = dict(controls=controls, workbook=audit, deck=layout, period_values_matched=True,
                      recalculated_cells=render(folder, Path(tmp)/"profile") if previews else None)
        write(folder / "checks.json", report)
        folder.rename(out)
        return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model", type=Path, default=MODEL)
    parser.add_argument("--commentary", type=Path, default=COMMENTARY)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--render", action="store_true", help="Check LibreOffice recalculation and export PDFs")
    args = parser.parse_args()
    try:
        require(bool(args.model == MODEL) == bool(args.commentary == COMMENTARY),
                "For custom inputs supply both --model and --commentary")
        print(json.dumps(build(args.model, args.commentary, args.out, args.render), indent=2))
    except (OSError, ValueError, KeyError, subprocess.TimeoutExpired) as error:
        parser.error(str(error))
