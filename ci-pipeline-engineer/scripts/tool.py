"""Model critical paths and limited CI runner capacity."""
from graphlib import TopologicalSorter


def run(case):
    jobs, capacity = case["jobs"], case["runners"]
    if not jobs or len(jobs) > 2000 or type(capacity) is not int or capacity < 1:
        raise ValueError("Check job count and capacity")
    children = {k: [] for k in jobs}
    seconds = {}
    deps = {}
    for key, spec in jobs.items():
        deps[key] = set(spec["needs"])
        if not isinstance(spec["needs"], list) or not deps[key] <= jobs.keys():
            raise ValueError("Expected a list of known job IDs")
        seconds[key] = spec["seconds"]
        if type(seconds[key]) is not int or seconds[key] <= 0:
            raise ValueError("Invalid job duration")
        for parent in deps[key]:
            children[parent].append(key)
    order = list(TopologicalSorter(deps).static_order())
    rank = {}
    for key in reversed(order):
        rank[key] = seconds[key] + max((rank[k] for k in children[key]), default=0)
    priority = lambda key: (-rank[key], key)
    node = min(jobs, key=priority)
    chain = [node]
    while children[node]:
        node = min(children[node], key=priority)
        chain.append(node)
    pending, done, active, plan = set(jobs), set(), {}, []
    now = 0
    while pending or active:
        ready = sorted((k for k in pending if deps[k] <= done), key=priority)
        for k in ready[:capacity - len(active)]:
            active[k] = now + seconds[k]
            plan.append({"job": k, "start": now, "end": active[k]})
            pending.remove(k)
        now = min(active.values())
        for k in list(active):
            if active[k] == now:
                done.add(k)
                del active[k]
    finish = {item["job"]: item["end"] for item in plan}
    for item in plan:
        ready_at = max((finish[parent] for parent in deps[item["job"]]), default=0)
        item["queue_seconds"] = item["start"] - ready_at
    bound = (sum(seconds.values()) + capacity - 1) // capacity
    earliest = {}
    for key in order:
        earliest[key] = max((earliest[k] + seconds[k] for k in deps[key]), default=0)
    slack = {k: rank[chain[0]] - rank[k] - earliest[k] for k in order}
    return {"slack_seconds": slack, "runner_utilization": sum(seconds.values())/(capacity*now),
            "critical_path": chain, "unlimited_seconds": rank[chain[0]],
            "lower_bound": max(bound, rank[chain[0]]), "makespan": now, "schedule": plan}


def main():
    import argparse
    import json
    from pathlib import Path

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", type=Path)
    args = parser.parse_args()
    try:
        case = json.loads(args.case.read_text(encoding="utf-8-sig"))
        if not isinstance(case, dict):
            raise ValueError("Expected a JSON object")
        print(json.dumps(run(case), indent=2, allow_nan=False))
    except (OSError, ValueError, TypeError, KeyError, AttributeError, IndexError,
            OverflowError, RecursionError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
