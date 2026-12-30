"""Compare tool exposure against explicit per-turn permissions."""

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


def names(values):
    require(isinstance(values, list), "Expected a list of identifiers")
    result = {label(v) for v in values}
    require(len(result) == len(values), "Duplicate identifier")
    return result


def distinct(pairs):
    obj = dict(pairs)
    require(len(obj) == len(pairs), "Duplicate JSON key")
    return obj


def invalid_number(_):
    raise ValueError("Use finite JSON numbers")


def run(case):
    reports, languages, seen = [], {}, set()
    for item in rows(case["route_cases"]):
        key, lang = label(item["id"]), label(item["language"])
        require(key not in seen, "Duplicate route case")
        seen.add(key)
        allowed, needed = names(item["allowed"]), names(item["required"])
        offline = item.get("expect_unavailable", False)
        require(
            type(offline) is bool and needed <= allowed and not (offline and allowed),
            "Inconsistent tool policy",
        )
        record = {"id": key}
        for state in ("before", "after"):
            menu = item[state]
            tools = names(menu["tools"])
            require(type(menu["unavailable"]) is bool, "unavailable must be boolean")
            mismatch = offline != menu["unavailable"]
            record[state] = dict(
                missing=sorted(needed - tools),
                unexpected=sorted(tools - allowed),
                availability_error=mismatch,
                passed=needed <= tools <= allowed and not mismatch,
            )
        a, b = record["before"]["passed"], record["after"]["passed"]
        record["change"] = (
            "regression" if a and not b else "fixed" if b and not a else "unchanged"
        )
        totals = languages.setdefault(lang, dict(cases=0, before=0, after=0))
        totals["cases"] += 1
        totals["before"] += a
        totals["after"] += b
        reports.append(record)
    return dict(
        hold=any(not r["after"]["passed"] for r in reports),
        languages=languages,
        cases=reports,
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
