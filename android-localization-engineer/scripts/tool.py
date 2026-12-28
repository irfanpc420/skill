"""Compare Android translations and format arguments."""
import re
from xml.etree import ElementTree as ET


def parse(text):
    if len(text) > 4_000_000 or "<!DOCTYPE" in text.upper():
        raise ValueError("Expected a small resource file without DTDs")
    try:
        root = ET.fromstring(text)
    except ET.ParseError as exc:
        raise ValueError("Invalid resource XML") from exc
    if root.tag != "resources":
        raise ValueError("Expected resources root")
    rows = {}
    for node in root:
        if node.tag not in ("string", "plurals"):
            continue
        key = (node.tag, node.attrib["name"])
        if key in rows:
            raise ValueError("Duplicate resource")
        forms = {}
        for item in ([node] if node.tag == "string" else node.findall("item")):
            kind = "text" if node.tag == "string" else item.attrib["quantity"]
            if kind in forms:
                raise ValueError("Duplicate quantity")
            forms[kind] = "" if node.get("formatted") == "false" else "".join(item.itertext())
        rows[key] = (node.get("translatable") != "false", forms)
    return rows


def signature(text):
    args = set()
    index = 0
    for match in re.finditer(r"%%|%(?:([1-9]\d*)\$)?[-+ 0,#(]*\d*(?:\.\d+)?([sSdDfFxX])|%", text):
        if match[0] == "%%":
            continue
        if match[0] == "%":
            return None
        if not match[1]:
            index += 1
        args.add((int(match[1] or index), match[2].lower()))
    return args


def run(case):
    source, target = parse(case["base"]), parse(case["translated"])
    issues = []
    for key, (translate, original) in sorted(source.items()):
        kind, name = key
        if not translate:
            if key in target:
                issues.append([name, "nontranslatable"])
            continue
        if key not in target:
            issues.append([name, "missing"])
            continue
        forms = target[key][1]
        if kind == "plurals" and ("other" not in forms or "other" not in original):
            issues.append([name, "missing_other"])
        if kind == "plurals":
            allowed = {"zero", "one", "two", "few", "many", "other"}
            required = case.get("required_quantities", [])
            if not isinstance(required, list) or set(required)-allowed:
                raise ValueError("Unknown plural category")
            for form in sorted(forms.keys()-allowed):
                issues.append([name, "invalid_quantity", form])
            for form in sorted(set(required)-forms.keys()-{"other"}):
                issues.append([name, "missing_quantity", form])
        for form, text in sorted(forms.items()):
            left = signature(original.get(form, original.get("other", "")))
            right = signature(text)
            if left is None or right is None:
                issues.append([name, "manual_format_review", form])
            elif left != right:
                issues.append([name, "arguments", form])
    return {"issues": issues, "extra": sorted(k[1] for k in target.keys() - source.keys())}


def main():
    import argparse
    import json
    from pathlib import Path

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", type=Path, nargs="?")
    parser.add_argument("--files", type=Path, nargs=2, metavar="SOURCE")
    args = parser.parse_args()
    try:
        if bool(args.case) == bool(args.files):
            parser.error("Choose a JSON case or --files")
        if args.files:
            case = {}
            for field, source in zip(["base","translated"], args.files):
                raw = source.read_text(encoding="utf-8-sig")
                case[field] = raw
        else:
            case = json.loads(args.case.read_text(encoding="utf-8-sig"))
        if not isinstance(case, dict):
            raise ValueError("Expected a JSON object")
        print(json.dumps(run(case), indent=2, allow_nan=False))
    except (OSError, ValueError, TypeError, KeyError, AttributeError, IndexError,
            OverflowError, RecursionError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
