"""Schedule independent work while serializing shared edits."""

from graphlib import TopologicalSorter, CycleError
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
    workers = number(case["workers"], "workers", 1)
    duration, deps, locks, load = {}, {}, {}, {}
    for row in rows(case["agent_jobs"]):
        key = label(row["id"])
        require(key not in deps and len(deps) < 1000, "Use up to 1000 unique jobs")
        deps[key], locks[key] = names(row["needs"]), names(row["locks"])
        duration[key] = number(row["seconds"], "seconds", 1)
        for lock in locks[key]:
            load[lock] = load.get(lock, 0) + duration[key]
    require(all(d <= deps.keys() for d in deps.values()), "Unknown predecessor")
    try:
        order = list(TopologicalSorter(deps).static_order())
    except CycleError as exc:
        raise ValueError("Dependency cycle") from exc
    tail = duration.copy()
    for key in reversed(order):
        for parent in deps[key]:
            tail[parent] = max(tail[parent], duration[parent] + tail[key])
    waiting = sorted(order, key=lambda k: (-tail[k], k))
    running, done, busy, result = {}, set(), set(), []
    now = 0
    while waiting or running:
        for key, end in list(running.items()):
            if end == now:
                busy.difference_update(locks[key])
                done.add(key)
                del running[key]
        deferred = []
        for key in waiting:
            if len(running) >= workers or not deps[key] <= done or busy & locks[key]:
                deferred.append(key)
                continue
            running[key] = now + duration[key]
            busy.update(locks[key])
            result.append(dict(id=key, start=now, end=running[key]))
        waiting = deferred
        if running:
            now = min(running.values())
    work = sum(duration.values())
    lower = max(
        max(tail.values()),
        (work + workers - 1) // workers,
        max(load.values(), default=0),
    )
    return dict(
        schedule=result,
        seconds=now,
        serial_seconds=work,
        lower_bound=lower,
        critical_seconds=max(tail.values()),
        lock_seconds=load,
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
