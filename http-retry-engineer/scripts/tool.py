"""Bound retries by replay safety, deadlines and Retry-After."""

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
    for k in ("budget_ms", "base_ms", "cap_ms", "min_attempt_ms", "max_attempts"):
        number(case[k], k, 1)
    require(type(case["replay_safe"]) is bool, "Set replay_safe explicitly")
    data = rows(case["retry_attempts"])
    elapsed, trace, delay = 0, [], min(case["base_ms"], case["cap_ms"])
    for i, r in enumerate(data, 1):
        code = number(r["status"], "status")
        require(code == 0 or 200 <= code <= 599, "Invalid final status")
        elapsed += number(r["duration_ms"], "duration_ms")
        wait = max(delay, number(r.get("retry_after_ms", 0), "retry_after_ms"))
        if 200 <= code < 300:
            action = "success"
        elif code not in (0, 408, 425, 429, 500, 502, 503, 504):
            action = "stop"
        elif not case["replay_safe"]:
            action = "reconcile"
        elif i >= case["max_attempts"]:
            action = "attempt_limit"
        elif elapsed + wait + case["min_attempt_ms"] > case["budget_ms"]:
            action = "deadline"
        else:
            action = "retry"
        trace.append(
            dict(
                attempt=i,
                action=action,
                elapsed_ms=elapsed,
                wait_ms=wait if action == "retry" else None,
            )
        )
        if action != "retry":
            break
        if i < len(data):
            elapsed += wait
        delay = min(delay * 2, case["cap_ms"])
    return dict(
        action=action,
        trace=trace,
        over_budget=elapsed > case["budget_ms"],
        disallowed_attempts=len(data) - len(trace),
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
