"""Compare matched model runs under hard cost and latency limits."""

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
    tasks = names(rows(case["benchmark_tasks"]))
    critical = names(case["critical"])
    require(critical <= tasks, "Unknown critical task")
    budget = number(case["budget_micro_usd"], "budget_micro_usd")
    limit = number(case["p95_limit_ms"], "p95_limit_ms")
    floor = number(case["min_success_pct"], "min_success_pct")
    require(floor <= 100, "min_success_pct cannot exceed 100")
    groups = {}
    for row in rows(case["model_runs"]):
        task, route = label(row["task"]), label(row["route"])
        group = groups.setdefault(route, {})
        require(
            task in tasks and task not in group, "Unrecognized or repeated route/task"
        )
        require(type(row["verified"]) is bool, "verified must be boolean")
        number(row["attempts"], "attempts", 1)
        number(row["ms"], "ms")
        if row["micro_usd"] is not None:
            number(row["micro_usd"], "micro_usd")
        group[task] = row
    require(case["baseline"] in groups, "Missing baseline")
    base = groups[case["baseline"]]
    reports, rank = [], []
    for route, group in sorted(groups.items()):
        verified = {k for k, v in group.items() if v["verified"]}
        paired = [
            int(group[k]["verified"]) - int(base[k]["verified"])
            for k in group.keys() & base.keys()
        ]
        missing = sorted(tasks - group.keys())
        times = sorted(v["ms"] for v in group.values())
        p95 = times[(95 * len(times) - 1) // 100]
        prices = [v["micro_usd"] for v in group.values()]
        cost = None if None in prices else sum(prices)
        retries = sum(v["attempts"] - 1 for v in group.values())
        gates = [
            name
            for name, failed in [
                ("missing", missing),
                ("critical", critical - verified),
                ("quality", 100 * len(verified) < floor * len(tasks)),
                ("latency", p95 > limit),
                ("unknown_cost", cost is None),
                ("budget", cost is not None and cost > budget),
            ]
            if failed
        ]
        if not gates:
            rank.append((-len(verified), cost, p95, retries, route))
        reports.append(
            dict(
                route=route,
                tasks=len(group),
                verified=len(verified),
                missing=missing,
                wins=paired.count(1),
                losses=paired.count(-1),
                paired=len(paired),
                micro_usd=cost,
                p95_ms=p95,
                retries=retries,
                blocked=gates,
            )
        )
    return dict(recommended=min(rank)[-1] if rank else None, routes=reports)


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
