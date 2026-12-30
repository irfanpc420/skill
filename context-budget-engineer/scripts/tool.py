"""Keep tool exchanges intact within a measured context window."""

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
    cap = number(case["limit_tokens"], "limit_tokens", 1)
    budget = (
        cap
        - number(case["reserve_tokens"], "reserve_tokens")
        - number(case["overhead_tokens"], "overhead_tokens")
    )
    blocks, pinned = {}, set()
    for i, row in enumerate(rows(case["context_blocks"])):
        require(i < 2000, "At most 2000 blocks")
        key, needs = label(row["id"]), names(row.get("needs", []))
        require(
            key not in blocks and needs <= blocks.keys(),
            "Use unique blocks and earlier dependencies",
        )
        require(type(row.get("pinned", False)) is bool, "pinned must be boolean")
        if row.get("pinned"):
            pinned.add(key)
        blocks[key] = (
            number(row["tokens"], "tokens", 1),
            needs,
            number(row.get("priority", 0), "priority"),
            i,
        )

    def closure(keys, exclude):
        pending, result = list(keys), set()
        while pending:
            key = pending.pop()
            if key not in exclude and key not in result:
                result.add(key)
                pending.extend(blocks[key][1])
        return result

    previous = case.get("previous_ids", [])
    names(previous)
    kept = closure(pinned, set())
    used = sum(blocks[k][0] for k in kept)
    if used > budget:
        return dict(fits=False, shortfall=used - budget, mandatory_tokens=used, kept=[])
    for k in sorted(blocks, key=lambda k: blocks[k][2:], reverse=True):
        extra = closure([k], kept)
        size = sum(blocks[j][0] for j in extra)
        if used + size <= budget:
            used += size
            kept.update(extra)
    ordered = [k for k in blocks if k in kept]
    prefix = 0
    for old, new in zip(previous, ordered):
        if old != new:
            break
        prefix += blocks[new][0]
    return dict(
        fits=True,
        kept=ordered,
        dropped=[k for k in blocks if k not in kept],
        input_blocks=used,
        spare=budget - used,
        shared_prefix_tokens=prefix,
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
