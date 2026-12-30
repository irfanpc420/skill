"""Replay update claims, completion order and final delivery."""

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
    batch = rows(case["telegram_batch"])
    for key in batch:
        number(key, "update ID")
    require(sorted(set(batch)) == batch, "IDs must be unique and increasing")
    started, done, pending, issues = set(), set(), {}, []
    rejected = set()
    known, cursor, offset = set(batch), 0, 0

    def frontier():
        return batch[cursor] if cursor < len(batch) else batch[-1] + 1

    for i, row in enumerate(rows(case["delivery_events"]), 1):

        def flag(code):
            issues.append(dict(event=i, code=code))

        kind = row["kind"]
        if kind == "offset":
            value = number(row["next"], "next")
            if value < offset:
                flag("offset_regressed")
            if value > frontier():
                flag("unsafe_offset")
            offset = value
            continue
        key = number(row["id"], "id")
        require(key in known, "Update outside the declared window")
        if kind == "start":
            if key in started or key in done:
                flag("duplicate_start")
            started.add(key)
        elif kind in ("decide", "skip"):
            if key in done or (kind == "decide") != (key in started):
                flag("invalid_decision")
                continue
            done.add(key)
            while cursor < len(batch) and batch[cursor] in done:
                cursor += 1
        else:
            require(kind in ("send", "confirmed", "rejected"), "Unknown delivery event")
            slot = key, label(row["part"])
            if key not in started:
                flag("missing_start")
            if kind == "send":
                if slot in pending:
                    flag("repeat_confirmed" if pending[slot] else "ambiguous_retry")
                else:
                    rejected.discard(slot)
                    pending[slot] = False
            elif pending.get(slot) is not False:
                flag("unexpected_ack")
            elif kind == "confirmed":
                pending[slot] = True
            else:
                rejected.add(slot)
                del pending[slot]
    outstanding = [list(k) for k, v in pending.items() if not v]
    return dict(
        hold=bool(issues or outstanding or rejected or known - done),
        rejected=[list(k) for k in sorted(rejected)],
        safe_next=frontier(),
        undecided=sorted(known - done),
        unconfirmed=outstanding,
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
