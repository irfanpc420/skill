"""Project selected fields from a sample of JSON records."""


def validate(spec):
    fields = spec["select"]
    if not isinstance(fields, list) or not fields or not all(isinstance(f,str) and f for f in fields):
        raise ValueError("Expected a nonempty field list")
    if len(set(fields)) != len(fields) or not isinstance(spec["where"],dict):
        raise ValueError("Duplicate field or invalid filter")

    defaults = spec.get("defaults", {})
    if not isinstance(defaults, dict) or defaults.keys()-set(fields):
        raise ValueError("Defaults must refer to selected fields")
    rename = spec.get("rename", {})
    if not isinstance(rename, dict) or not rename.keys() <= set(fields):
        raise ValueError("Rename selected keys only")
    names = [rename.get(key, key) for key in fields]
    if any(not isinstance(x, str) or not x for x in names) or len(set(names)) != len(names):
        raise ValueError("Ambiguous output names")


def equal(a, b):
    if type(a) is not type(b):
        return False
    if isinstance(a, list):
        return len(a) == len(b) and all(equal(x, y) for x, y in zip(a, b))
    if isinstance(a, dict):
        return a.keys() == b.keys() and all(equal(a[k], v) for k, v in b.items())
    return a == b


def transform(spec, row):
    if not isinstance(row, dict):
        raise ValueError("Expected object")
    if any(k not in row or not equal(row[k], v) for k,v in spec["where"].items()):
        return None
    rename = spec.get("rename", {})
    return {rename.get(k, k): (row[k] if k in row else spec.get("defaults", {})[k]) for k in spec["select"]}


def run(case):
    validate(case)
    return [result for record in case["rows"] if (result := transform(case, record)) is not None]


def main():
    import argparse
    import json
    from pathlib import Path

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", type=Path)
    args = parser.parse_args()
    try:
        value = json.loads(args.case.read_text(encoding="utf-8-sig"))
        if not isinstance(value, dict):
            raise ValueError("Expected a JSON object")
        print(json.dumps(run(value), ensure_ascii=False, indent=2, allow_nan=False))
    except (OSError, ValueError, TypeError, KeyError, AttributeError, IndexError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
