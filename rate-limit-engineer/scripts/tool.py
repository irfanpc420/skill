"""Replay shared and per-tenant token buckets with exact refill."""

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
    specs = [case["global_bucket"], case["tenant_bucket"]]
    for s in specs:
        number(s["capacity"], "capacity", 1)
        number(s["per_second"], "per_second", 1)
    last = 0
    buckets, decisions = {}, []
    for r in rows(case["arrivals"]):
        t = number(r["ms"], "ms")
        require(t >= last, "Arrivals out of order")
        last = t
        cost = 1000 * number(r["cost"], "cost", 1)
        keys = [None, label(r["tenant"])]
        waits = []
        for key, s in zip(keys, specs):
            cap, rate = s["capacity"] * 1000, s["per_second"]
            ts, balance = buckets.get(key, (0, cap))
            available = min(cap, balance + (t - ts) * rate)
            buckets[key] = (t, available)
            waits.append(
                None if cost > cap else max(0, (cost - available + rate - 1) // rate)
            )
        delay = None if None in waits else max(waits)
        if delay == 0:
            for key in keys:
                buckets[key] = (t, buckets[key][1] - cost)
        decisions.append(dict(admit=delay == 0, retry_ms=delay))
    return dict(decisions=decisions, accepted=sum(d["admit"] for d in decisions))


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
