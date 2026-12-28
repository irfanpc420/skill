"""Generate a deterministic constrained pairwise matrix."""
from itertools import combinations, product
from math import prod


def run(case):
    axes = case["axes"]
    keys = list(axes)
    if not 2 <= len(keys) <= 12 or prod(map(len, axes.values())) > 4096:
        raise ValueError("Matrix too large or too few axes")
    for values in axes.values():
        if not values or not all(isinstance(x, str) for x in values) or len(values) != len(set(values)):
            raise ValueError("Expected unique string levels")
    strength = case.get("strength", 2)
    if type(strength) is not int or strength not in (2, 3) or strength > len(keys):
        raise ValueError("Choose pairwise or three-way coverage within the axis count")
    if strength == 3 and prod(map(len, axes.values())) > 512:
        raise ValueError("Limit three-way enumeration to 512 combinations")
    for rule in case["exclude"]:
        if not rule or any(k not in axes or v not in axes[k] for k, v in rule.items()):
            raise ValueError("Bad exclusion")
    candidates = []
    for values in product(*axes.values()):
        row = dict(zip(keys, values))
        if any(rule.items() <= row.items() for rule in case["exclude"]):
            continue
        candidates.append((row, set(combinations(row.items(), strength))))
    if not candidates:
        raise ValueError("Infeasible matrix")
    uncovered = set().union(*(pairs for _, pairs in candidates))
    total = len(uncovered)
    chosen = []
    for row in case.get("pinned", []):
        if not isinstance(row, dict) or row in chosen or row not in [c[0] for c in candidates]:
            raise ValueError("Pinned cases must be unique, complete and feasible")
        selected = {key: row[key] for key in keys}
        chosen.append(selected)
        uncovered.difference_update(combinations(selected.items(), strength))
    initial = len(chosen)
    if len(keys) == strength:
        chosen.extend(row for row, pair in candidates if pair & uncovered)
    else:
        while uncovered:
            row, pairs = max(candidates, key=lambda x: len(x[1] & uncovered))
            chosen.append(row)
            uncovered.difference_update(pairs)
    absent = [[k, v] for k in keys for v in axes[k] if not any(row[k] == v for row in chosen)]
    pairs = {pair for row in chosen for pair in combinations(row.items(), 2)}
    return {"strength": strength, "interactions": total, "pinned_count": initial,
            "feasible": len(candidates), "pairs": len(pairs),
            "unused_levels": absent, "cases": chosen}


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
