"""Reconcile on-hand stock, reservations and shipments."""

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
    stock = case["opening_stock"].copy()
    end = case["closing_stock"]
    require(stock and stock.keys() == end.keys(), "Supply matching stock maps")
    for k in stock:
        label(k)
        number(stock[k], "opening")
        number(end[k], "closing")
    seen, holds, reserved, issues = {}, {}, dict.fromkeys(stock, 0), []
    for i, m in enumerate(rows(case["movements"]), 1):
        key, sku, kind, n = (
            label(m["id"]),
            m["sku"],
            m["kind"],
            number(m["qty"], "qty", 1),
        )
        require(
            sku in stock and kind in ("receive", "ship", "reserve", "release"),
            "Unknown SKU or kind",
        )
        if key in seen:
            issues.append([i, "duplicate" if seen[key] == m else "conflict"])
            continue
        seen[key] = m
        if kind == "receive":
            stock[sku] += n
            continue
        slot = sku, label(m["order"])
        if kind == "reserve":
            if stock[sku] - reserved[sku] < n:
                issues.append([i, "oversell"])
                continue
            reserved[sku] += n
            holds[slot] = holds.get(slot, 0) + n
        elif holds.get(slot, 0) < n:
            issues.append([i, "overdraw"])
        else:
            reserved[sku] -= n
            holds[slot] -= n
            if kind == "ship":
                stock[sku] -= n
    delta = {k: stock[k] - end[k] for k in stock if stock[k] != end[k]}
    return dict(
        hold=bool(delta or issues),
        issues=issues,
        on_hand=stock,
        reserved=reserved,
        delta=delta,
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
