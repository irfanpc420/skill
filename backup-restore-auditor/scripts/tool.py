"""Measure restore time, data loss and missing recovery checks."""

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
    incident = number(case["incident"], "incident")
    recovery = number(case["verified_at"], "verified_at") - incident
    require(recovery >= 0, "Verification must follow the incident")
    loss_cap = number(case["max_loss_s"], "max_loss_s")
    restore_cap = number(case["max_restore_s"], "max_restore_s")
    chain = rows(case["backup_chain"])
    require(chain[0]["kind"] == "full", "Start from a full backup")
    end = number(chain[0]["end"], "end")
    gaps = []
    for i, seg in enumerate(chain[1:], 2):
        start = number(seg["start"], "start")
        next_end = number(seg["end"], "end")
        require(seg["kind"] == "delta" and next_end > start, "Invalid delta")
        if start != end:
            gaps.append(i)
        end = next_end
    require(all(r["end"] <= incident for r in chain), "Backup extends beyond incident")
    required = names(rows(case["required_checks"]))
    checks = case["checks"]
    require(all(type(v) is bool for v in checks.values()), "Checks must be boolean")
    missing = sorted(k for k in required if not checks.get(k))
    loss = None if gaps else incident - end
    return dict(
        hold=bool(missing or gaps or recovery > restore_cap or loss > loss_cap),
        loss_s=loss,
        restore_s=recovery,
        discontinuities=gaps,
        unverified=missing,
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
