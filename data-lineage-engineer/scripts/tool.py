"""Trace changed datasets to downstream reports and owners."""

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
    from graphlib import TopologicalSorter, CycleError
    from collections import deque

    parents, children, owners = {}, {}, {}
    for row in rows(case["datasets"]):
        key = label(row["id"])
        require(
            key not in parents and len(parents) < 2000, "Use up to 2000 unique datasets"
        )
        parents[key] = names(row["inputs"])
        owners[key] = label(row["owner"])
        for src in parents[key]:
            children.setdefault(src, []).append(key)
    start = names(rows(case["changed"]))
    require(
        start <= parents.keys() and children.keys() <= parents.keys(), "Missing dataset"
    )
    try:
        order = list(TopologicalSorter(parents).static_order())
    except CycleError as exc:
        raise ValueError("Lineage cycle") from exc
    q = deque(sorted(start))
    via = {k: [k] for k in q}
    while q:
        k = q.popleft()
        for dest in sorted(children.get(k, [])):
            if dest not in via:
                via[dest] = via[k] + [dest]
                q.append(dest)
    level = {}
    for k in order:
        if k in via:
            level[k] = 1 + max((level[p] for p in parents[k] if p in via), default=-1)
    stages = [[] for _ in range(max(level.values()) + 1)]
    for k in sorted(level):
        stages[level[k]].append(k)
    return dict(stages=stages, paths=via, owners=sorted({owners[k] for k in via}))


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
