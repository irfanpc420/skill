"""Replay modal tab order, reverse navigation and focus restoration."""

import argparse
import json
from pathlib import Path


def require(ok, message):
    if not ok:
        raise ValueError(message)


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
    order = rows(case["focus_order"])
    require(label(case["trigger"]) not in names(order), "Trigger must be outside")
    trace = rows(case["focus_trace"])
    require(
        len(trace) >= 2
        and trace[0]["action"] == "open"
        and trace[-1]["action"] == "close",
        "Capture open through close",
    )
    edges = {(key, a) for key in order for a in ("tab", "backtab")}
    errors, pos = [], 0
    for i, event in enumerate(trace):
        action, actual = event["action"], label(event["focus"])
        if 0 < i < len(trace) - 1:
            require(action in ("tab", "backtab"), "Use tab or backtab in the dialog")
            source = order[pos]
            pos = (pos + (1 if action == "tab" else -1)) % len(order)
            if trace[i - 1]["focus"] == source and actual == order[pos]:
                edges.discard((source, action))
        want = case["trigger"] if action == "close" else order[pos]
        if actual != want:
            errors.append(dict(step=i + 1, expected=want, observed=actual))
    return dict(hold=bool(errors or edges), errors=errors, unverified=sorted(edges))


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
