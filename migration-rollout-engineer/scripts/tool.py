"""Check mixed-version reads, writes and rollback compatibility."""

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
    versions = {
        label(k): (names(v["reads"]), names(v["writes"]))
        for k, v in case["revisions"].items()
    }
    seen, issues = set(), []
    for step in rows(case["rollout_stages"]):
        sid = label(step["id"])
        fields, filled = names(step["columns"]), names(step["backfilled"])
        live, rollback = names(rows(step["live"])), names(step["rollback"])
        require(
            sid not in seen and filled <= fields and live | rollback <= versions.keys(),
            "Check stage IDs, versions and filled columns",
        )
        seen.add(sid)
        for reader in sorted(live | rollback):
            need, produces = versions[reader]
            for code, gap in [
                ("absent_column", (need | produces) - fields),
                ("backfill", need - filled),
            ]:
                if gap:
                    issues.append(
                        dict(stage=sid, reader=reader, code=code, fields=sorted(gap))
                    )
            for writer in sorted(live | {reader}):
                gap = need - versions[writer][1]
                if gap:
                    issues.append(
                        dict(
                            stage=sid,
                            reader=reader,
                            writer=writer,
                            code="write_gap",
                            fields=sorted(gap),
                        )
                    )
    return dict(
        hold=bool(issues),
        first_blocked=issues[0]["stage"] if issues else None,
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
