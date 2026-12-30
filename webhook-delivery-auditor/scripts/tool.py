"""Distinguish repeated events from conflicting versions and gaps."""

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


def distinct(pairs):
    obj = dict(pairs)
    require(len(obj) == len(pairs), "Duplicate JSON key")
    return obj


def invalid_number(_):
    raise ValueError("Use finite JSON numbers")


def run(case):
    base = case["initial_versions"]
    for k, n in base.items():
        label(k)
        number(n, "version")
    seen, groups, duplicates, stale, conflicts = {}, {k: {} for k in base}, [], [], []
    for i, r in enumerate(rows(case["webhook_events"]), 1):
        key, entity, v = (
            label(r["id"]),
            label(r["entity"]),
            number(r["version"], "version", 1),
        )
        sig = entity, v, label(r["payload"])
        require(entity in base, "Missing entity watermark")
        if key in seen:
            (duplicates if seen[key] == sig else conflicts).append(i)
            continue
        seen[key] = sig
        if v <= base[entity]:
            stale.append(i)
        elif v in groups[entity]:
            conflicts.append(i)
        else:
            groups[entity][v] = key
    gaps, watermarks = {}, base.copy()
    for entity, versions in groups.items():
        cursor = base[entity] + 1
        for v in sorted(versions):
            if v > cursor:
                gaps.setdefault(entity, []).append([cursor, v - 1])
            if entity not in gaps:
                watermarks[entity] = v
            cursor = v + 1
    return dict(
        hold=bool(conflicts or gaps),
        duplicates=duplicates,
        stale=stale,
        conflicts=conflicts,
        gaps=gaps,
        watermarks=watermarks,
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
