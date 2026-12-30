"""Trace redirects to final routes and identify broken chains."""

import argparse
import json
from pathlib import Path


def require(ok, message):
    if not ok:
        raise ValueError(message)


def number(value, name, minimum=0):
    require(
        type(value) is int and value >= minimum,
        f"{name} must be an integer >= {minimum}",
    )
    return value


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
    mapping = case["redirects"]
    sources = names(list(mapping.keys()))
    published = names(case["published"])
    starts = names(rows(case["entry_paths"])) | sources
    require(not sources & published, "A path cannot be both published and redirected")
    for path in starts | published | set(mapping.values()):
        require(
            label(path).startswith("/")
            and not path.startswith("//")
            and not any(c in path for c in "?#"),
            "Use same-site paths only",
        )
    cap = number(case["max_hops"], "max_hops")
    work = 0
    report = []
    for start in sorted(starts):
        seen = set()
        chain = [start]
        while chain[-1] in mapping and chain[-1] not in seen:
            work += 1
            require(work <= 200000, "Reduce the number of paths or split the map")
            seen.add(chain[-1])
            chain.append(mapping[chain[-1]])
        end = chain[-1]
        state = (
            "cycle"
            if end in seen
            else "missing"
            if end not in published
            else "long"
            if len(chain) - 1 > cap
            else "ok"
        )
        report.append(dict(path=start, chain=chain, state=state))
    return dict(hold=any(r["state"] != "ok" for r in report), routes=report)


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
