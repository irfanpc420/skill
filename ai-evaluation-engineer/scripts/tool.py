"""Summarize paired benchmark scores with deterministic bootstrap intervals."""
import random
import statistics


def run(case):
    old, new = case["baseline"], case["candidate"]
    if not old or old.keys() != new.keys() or len(old) > 5000:
        raise ValueError("Need 1 to 5000 matched case IDs")
    critical, floor = set(case["critical"]), case.get("floor", 1)
    if not critical <= old.keys():
        raise ValueError("Unknown critical ID")
    if any(type(x) not in (int, float) or not 0 <= x <= 1 for x in [*old.values(), *new.values(), floor]):
        raise ValueError("Scores must be between 0 and 1")
    diffs = {k:new[k]-old[k] for k in sorted(old)}
    changes = list(diffs.values())
    rng = random.Random(772)
    means = sorted(statistics.fmean(rng.choices(changes, k=len(changes))) for _ in range(2000))
    failures = sorted(k for k in critical if diffs[k] < 0 or new[k] < floor)
    slices = {}
    for name, members in case.get("slices", {}).items():
        if (not isinstance(members, list) or not members or len(set(members)) != len(members)
                or not set(members) <= old.keys()):
            raise ValueError("Use unique, matched IDs within each slice")
        slices[name] = {"cases": len(members),
                        "mean_delta": statistics.fmean(diffs[k] for k in members),
                        "losses": sum(diffs[k] < 0 for k in members),
                        "lowest_delta_id": min(members, key=lambda k: (diffs[k], k))}
    limits = case.get("min_slice_delta", {})
    if not isinstance(limits, dict) or limits.keys() - slices.keys() or any(
            type(x) not in (int, float) or not -1 <= x <= 1 for x in limits.values()):
        raise ValueError("Set a minimum delta between -1 and 1 for a named slice")
    below = sorted(k for k, limit in limits.items()
                   if slices[k]["mean_delta"] < limit - 1e-12)
    margin = case.get("allowed_loss", 0)
    if type(margin) not in (int, float) or not 0 <= margin <= 1:
        raise ValueError("Invalid allowed loss")
    decision = ("block" if failures or below or means[1949] < -margin else
                "inconclusive" if len(old) < 20 or means[49] < -margin else "within_margin")
    return {"decision": decision, "slice_failures": below, "slices": slices, "cases":len(old), "mean_delta":statistics.fmean(changes),
            "interval95":[means[49], means[1949]], "critical_failures":failures,
            "regressions":sorted(k for k,v in diffs.items() if v < 0),
            "wins":sum(v > 0 for v in changes), "ties":changes.count(0),
            "small_sample":len(old)<20}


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
