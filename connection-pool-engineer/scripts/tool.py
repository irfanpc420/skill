"""Replay FIFO connection demand under a database-wide cap."""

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
    import heapq

    size = number(case["pool_size"], "pool_size", 1)
    fleet = size * number(case["replicas"], "replicas", 1)
    free = (
        number(case["database_limit"], "limit", 1)
        - number(case["reserved"], "reserved")
        - fleet
    )
    limit = number(case["timeout_ms"], "timeout_ms")
    data = rows(case["checkout_trace"])
    slots = [0] * min(size, len(data))
    waits, expired, last = [], [], 0
    for index, row in enumerate(data, 1):
        t = number(row["arrival_ms"], "arrival_ms")
        hold = number(row["hold_ms"], "hold_ms", 1)
        require(t >= last, "Order arrivals first")
        last = t
        delay = max(0, slots[0] - t)
        if delay > limit:
            expired.append(index)
            continue
        waits.append(delay)
        heapq.heapreplace(slots, t + delay + hold)
    return dict(
        hold=bool(free < 0 or expired),
        headroom=free,
        connections=fleet,
        timeouts=expired,
        admitted=len(waits),
        p95_wait_ms=sorted(waits)[(95 * len(waits) - 1) // 100],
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
