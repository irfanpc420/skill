"""Inspect XLSX formula drift and cached control totals without evaluating formulas."""
from collections import Counter
from io import BytesIO
from zipfile import ZipFile, BadZipFile
from openpyxl import Workbook, load_workbook
from openpyxl.formula.translate import Translator, TranslatorError
from openpyxl.utils import range_boundaries


def inspect(case, path=None):
    if path:
        try:
            with ZipFile(path) as archive:
                if sum(f.file_size for f in archive.infolist()) > 64*1024**2:
                    raise ValueError("Large workbook")
            raw = path.read_bytes()
            book, saved = [load_workbook(BytesIO(raw), data_only=v, keep_links=False) for v in (False,True)]
        except BadZipFile as exc:
            raise ValueError("Invalid XLSX") from exc
    else:
        book, saved = Workbook(), Workbook()
        for row in case["rows"]:
            book.active.append(row)
    issues = []
    counts = Counter()

    def flag(sheet, cell, reason):
        issues.append(dict(sheet=sheet.title, cell=cell.coordinate, reason=reason))

    for sheet in book:
        if sheet.max_row*sheet.max_column > 500000:
            raise ValueError("Limit used range")
        for row in sheet:
            for cell in row:
                if cell.data_type == "e":
                    flag(sheet,cell,"error")
                if cell.data_type != "f":
                    continue
                counts[sheet.title] += 1
                val = saved[sheet.title][cell.coordinate]
                if val.data_type == "e":
                    flag(sheet,cell,"cached_error")
                elif val.value is None:
                    flag(sheet,cell,"cache_unknown")
                if not isinstance(cell.value,str):
                    flag(sheet,cell,"array_review")
                elif "#REF!" in cell.value.upper():
                    flag(sheet,cell,"broken_reference")
                elif "[" in cell.value and "]" in cell.value and "!" in cell.value:
                    flag(sheet,cell,"link_review")

    def locate(ref):
        name, _, addr = ref.rpartition("!")
        sheet = book[name] if name else book.active
        x, y, endx, endy = range_boundaries(addr)
        if None in (x,y,endx,endy) or not 1 <= x <= endx <= 16384 or not 1 <= y <= endy <= 1048576:
            raise ValueError("Expected bounded A1 range")
        return sheet, x, y, endx, endy

    for ref in case.get("fills", []):
        sheet, x, y, endx, endy = locate(ref)
        if x != endx or not 1 <= endy-y <= 10000:
            raise ValueError("Select one formula column including a trusted first formula")
        anchor = sheet.cell(y,x)
        if anchor.data_type != "f" or not isinstance(anchor.value, str):
            raise ValueError("Missing anchor")
        translator = Translator(anchor.value,origin=anchor.coordinate)
        for n in range(y+1,endy+1):
            cell = sheet.cell(n,x)
            try:
                if cell.data_type != "f":
                    flag(sheet,cell,"gap" if cell.value is None else "hardcoded")
                elif translator.translate_formula(cell.coordinate) != cell.value:
                    flag(sheet,cell,"formula_drift")
            except TranslatorError:
                flag(sheet,cell,"translation_review")
    for ref, expected in case.get("controls", {}).items():
        sheet,x,y,a,b = locate(ref)
        if (a,b) != (x,y) or expected is None:
            raise ValueError("One populated control per address")
        value = saved[sheet.title].cell(y,x).value if path else sheet.cell(y,x).value
        if value != expected or isinstance(expected,bool) != isinstance(value,bool):
            flag(sheet,sheet.cell(y,x),"control_mismatch")
    return dict(formulas=dict(counts), issues=issues, review=bool(issues))


def main():
    import argparse
    import json
    from pathlib import Path

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", type=Path)
    parser.add_argument("--file", type=Path)
    args = parser.parse_args()
    try:
        case = json.loads(args.case.read_text(encoding="utf-8-sig"))
        result = inspect(case, args.file)
        print(json.dumps(result, indent=2, allow_nan=False))
    except (ValueError, KeyError, TypeError, AttributeError, ArithmeticError, OSError, IndexError) as exc:
        if isinstance(exc, KeyError):
            detail = f"Missing key {exc}"
        elif isinstance(exc, FileExistsError):
            detail = "Output exists. Choose a new path"
        elif isinstance(exc, OSError):
            detail = exc.strerror or "File access failed"
        else:
            detail = str(exc) or "Check the input structure"
        clean = "".join(c if c.isprintable() else " " for c in detail)
        parser.error(f"{type(exc).__name__}: {clean[:240]}")


if __name__ == "__main__":
    main()
