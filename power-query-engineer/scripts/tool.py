"""Preflight an allowlist of local CSVs and compile an Excel Power Query M function."""
import csv
from datetime import date
import re

TYPES = {"text":"type text","integer":"Int64.Type","decimal":"type number","date":"type date"}


def validate(case):
    files, columns, keys = case["files"], case["columns"], case["keys"]
    if not isinstance(files,list) or not 1 <= len(files) <= 100 or any(
            not re.fullmatch(r"[A-Za-z0-9_-]+\.csv", f) for f in files):
        raise ValueError("Simple CSV file names only")
    if len(set(f.lower() for f in files)) != len(files):
        raise ValueError("Repeated source")
    if not isinstance(columns,dict) or not columns or any(
            not re.fullmatch("[A-Za-z][A-Za-z0-9_ ]{0,60}", k) or k.strip()!=k or
            k.lower()=="sourcefile" or v not in TYPES for k,v in columns.items()):
        raise ValueError("Invalid schema")
    if len({k.lower() for k in columns}) != len(columns):
        raise ValueError("Ambiguous columns")
    if not isinstance(keys,list) or not keys or len(set(keys))!=len(keys) or any(
            columns[k]!="text" for k in keys):
        raise ValueError("Use text keys")


def preflight(case, root):
    validate(case)
    seen, counts = set(), []
    for name in case["files"]:
        path = root/name
        if path.is_symlink() or not path.is_file():
            raise ValueError("Local files only")
        with path.open(encoding="utf-8-sig",newline="") as stream:
            data = csv.reader(stream,strict=True)
            fields = next(data,[])
            if len(set(fields))!=len(fields) or set(fields)!=case["columns"].keys():
                raise ValueError("Schema drift")
            count = 0
            for row in data:
                if len(row)!=len(fields):
                    raise ValueError("Ragged record")
                record = dict(zip(fields,row))
                for col,kind in case["columns"].items():
                    v = record[col]
                    if not v.strip() or v.strip()!=v:
                        raise ValueError("Blank or padded field")
                    if kind == "integer" and (not re.fullmatch("-?[0-9]+",v) or not -2**63<=int(v)<2**63):
                        raise ValueError("Integer required")
                    if kind == "decimal" and not re.fullmatch(r"-?[0-9]{1,12}(\.[0-9]{1,6})?",v):
                        raise ValueError("Decimal required")
                    if kind == "date" and date.fromisoformat(v).isoformat()!=v:
                        raise ValueError("ISO date required")
                key = tuple(record[k] for k in case["keys"])
                if key in seen:
                    raise ValueError("Duplicate key")
                seen.add(key)
                count += 1
            if not count:
                raise ValueError("Empty source")
            counts.append(count)
    return dict(rows=len(seen),per_file=counts)


def compile_m(case):
    validate(case)
    def names(items):
        return "{"+", ".join('"'+v+'"' for v in items)+"}"
    pairs = ", ".join('{"'+k+'", '+TYPES[v]+'}' for k,v in case["columns"].items())
    return f'''(folder as text) as table =>
let
    files = {names(case["files"])},
    fields = {names(case["columns"])},
    keys = {names(case["keys"])},
    load = (file as text) as table =>
        let
            raw = Csv.Document(File.Contents(folder & file), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
            headers = Table.PromoteHeaders(raw, [PromoteAllScalars=true]),
            aligned = if List.Sort(Table.ColumnNames(headers)) = List.Sort(fields)
                      then Table.SelectColumns(headers, fields) else error "Header mismatch",
            bad = Table.SelectRows(aligned, each List.AnyTrue(List.Transform(Record.FieldValues(_),
                   (v) => v = null or Text.Trim(v) = "" or Text.Trim(v) <> v))),
            clean = if Table.IsEmpty(aligned) or not Table.IsEmpty(bad) then error "Missing or padded data" else aligned,
            typed = Table.TransformColumnTypes(clean, {{{pairs}}}, "en-US"),
            valid = if Table.IsEmpty(Table.SelectRowsWithErrors(typed)) then typed else error "Conversion failure"
        in Table.AddColumn(valid, "SourceFile", each file, type text),
    combined = Table.Combine(List.Transform(files, load)),
    unique = if Table.RowCount(Table.Distinct(combined, keys)) = Table.RowCount(combined)
             then combined else error "Duplicate key"
in
    unique
'''


def main():
    import argparse
    import json
    from pathlib import Path

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", type=Path)
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    try:
        case = json.loads(args.case.read_text(encoding="utf-8-sig"))
        result = preflight(case,args.case.resolve().parent)
        code = compile_m(case)
        if args.out:
            with args.out.open("x",encoding="utf-8") as dest:
                dest.write(code)
        print(json.dumps(result, indent=2, allow_nan=False))
    except (csv.Error, ValueError, KeyError, TypeError, AttributeError, ArithmeticError, OSError, IndexError) as exc:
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
