"""Reconstruct writes and detect stale observations after restart."""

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


def distinct(pairs):
    obj = dict(pairs)
    require(len(obj) == len(pairs), "Duplicate JSON key")
    return obj


def invalid_number(_):
    raise ValueError("Use finite JSON numbers")


def run(case):
    states, observations, issues = {}, set(), []
    for index, row in enumerate(rows(case["journal_events"]), 1):
        kind = row["kind"]

        def flag(code):
            issues.append(dict(event=index, code=code))

        if kind in ("navigate", "restart"):
            observations.clear()
            continue
        if kind in ("observe", "reuse"):
            ref = label(row["ref"])
            if kind == "observe":
                observations.add(ref)
            elif ref not in observations:
                flag("stale_reference")
            continue
        require(
            kind in ("intent", "dispatch", "receipt", "return"), "Unknown journal event"
        )
        key = label(row["op"])
        op = states.setdefault(key, dict(payload=None, sends=0, receipt=None))
        if kind in ("intent", "dispatch"):
            fingerprint = label(row["payload"])
            if op["payload"] is not None and op["payload"] != fingerprint:
                flag("payload_changed")
            if kind == "intent":
                if op["sends"]:
                    flag("late_intent")
                if op["payload"] is None:
                    op["payload"] = fingerprint
            else:
                if op["payload"] is None:
                    flag("missing_intent")
                if op["sends"]:
                    flag("repeat_dispatch")
                op["sends"] += 1
        else:
            receipt = label(row["receipt"])
            if kind == "return":
                if op["receipt"] != receipt:
                    flag("unsupported_result")
            elif not op["sends"]:
                flag("receipt_without_send")
            elif op["receipt"] not in (None, receipt):
                flag("conflicting_receipt")
            else:
                op["receipt"] = receipt
    unresolved = sorted(k for k, v in states.items() if v["sends"] and not v["receipt"])
    prepared = sorted(k for k, v in states.items() if v["payload"] and not v["sends"])
    return dict(
        hold=bool(issues or unresolved),
        unresolved=unresolved,
        prepared=prepared,
        confirmed=sorted(k for k, v in states.items() if v["receipt"]),
        issues=issues,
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
