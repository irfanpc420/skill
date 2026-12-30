"""Compare field types, missing values and new nulls in JSON exports."""

import argparse
import json
from pathlib import Path


def require(ok, message):
    if not ok:
        raise ValueError(message)


def label(value):
    require(isinstance(value, str) and value.strip(), "Use nonempty text identifiers")
    return value


def rows(value):
    require(isinstance(value, list) and value, "Expected a nonempty list")
    return value


def distinct(pairs):
    obj = dict(pairs)
    require(len(obj) == len(pairs), "Duplicate JSON key")
    return obj


def invalid_number(_):
    raise ValueError("Use finite JSON numbers")


def profile(records):
    result = {}
    for row in rows(records):
        require(isinstance(row, dict) and row, "Expected nonempty record objects")
        for k, v in row.items():
            p = result.setdefault(
                label(k), dict(types=set(), missing=len(records), nulls=0)
            )
            p["missing"] -= 1
            if v is None:
                p["nulls"] += 1
            else:
                p["types"].add(
                    {
                        bool: "boolean",
                        int: "integer",
                        float: "number",
                        dict: "object",
                        list: "array",
                        str: "string",
                    }[type(v)]
                )
    for p in result.values():
        p["types"] = sorted(p["types"])
    return result


def run(case):
    old, new = profile(case["prior_rows"]), profile(case["current_rows"])
    risks = {}
    for k in sorted(old.keys() & new.keys()):
        changes = sorted(set(new[k]["types"]) - set(old[k]["types"]))
        changes.extend(
            "new_" + kind
            for kind in ("nulls", "missing")
            if new[k][kind] and not old[k][kind]
        )
        if changes:
            risks[k] = changes
    removed = sorted(old.keys() - new.keys())
    return dict(
        hold=bool(removed or risks),
        added=sorted(new.keys() - old.keys()),
        removed=removed,
        risks=risks,
        prior=old,
        current=new,
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", type=Path, help="Local JSON input, up to 8 MiB")
    args = parser.parse_args()
    try:
        with args.case.open("rb") as source:
            raw = source.read(8388609)
        require(len(raw) <= 8388608, "Input exceeds 8 MiB")
        data = json.loads(
            raw.decode("utf-8-sig"),
            object_pairs_hook=distinct,
            parse_constant=invalid_number,
        )
        require(isinstance(data, dict), "Expected an object")
        print(json.dumps(run(data), indent=2, allow_nan=False))
    except KeyError as exc:
        parser.error(f"Missing field {exc}")
    except (TypeError, IndexError, AttributeError, OverflowError, RecursionError):
        parser.error("Invalid field type, size or nesting. Check examples/case.json")
    except (OSError, ValueError) as exc:
        parser.error("".join(c if c.isprintable() else " " for c in str(exc))[:220])


if __name__ == "__main__":
    main()
