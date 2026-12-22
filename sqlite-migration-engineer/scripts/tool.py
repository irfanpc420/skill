"""Rehearse up/down/up on disposable SQLite and compare logical dumps."""
from contextlib import closing
import hashlib
import sqlite3


def run(case):
    with closing(sqlite3.connect(":memory:")) as db:
        db.execute("PRAGMA foreign_keys=ON")
        blocked = {sqlite3.SQLITE_ATTACH, sqlite3.SQLITE_DETACH}
        def policy(action, name, arg, *_):
            if action in blocked or (action == sqlite3.SQLITE_PRAGMA and arg and
                                     name.lower() in {"foreign_keys", "writable_schema", "temp_store_directory", "data_store_directory"}):
                return sqlite3.SQLITE_DENY
            return sqlite3.SQLITE_OK
        db.set_authorizer(policy)
        def snapshot(script):
            db.executescript(script)
            if db.in_transaction:
                raise ValueError("Unclosed transaction")
            if db.execute("PRAGMA foreign_key_check").fetchone():
                raise ValueError("Dangling foreign key")
            if db.execute("PRAGMA integrity_check").fetchone() != ("ok",):
                raise ValueError("Failed integrity check")
            return hashlib.sha256("\n".join(db.iterdump()).encode()).hexdigest()

        def forward():
            digest = snapshot(case["up"])
            for index, (query, expected) in enumerate(case["checks"]):
                if not query.lstrip().lower().startswith("select "):
                    raise ValueError("Use SELECT for checks")
                if db.execute(query).fetchmany(2) != [(expected,)]:
                    raise ValueError(f"Invariant {index + 1} failed")
            return digest

        try:
            start = snapshot(case["setup"])
            first = forward()
            if snapshot(case["down"]) != start:
                raise ValueError("Rollback differs from initial schema or data")
            if forward() != first:
                raise ValueError("Reapplication differs")
        except sqlite3.Error as error:
            raise ValueError(str(error)) from error
        return {"sqlite": sqlite3.sqlite_version, "rollback": "identical",
                "reapplied": True, "checks_per_run": len(case["checks"]), "after": first}

def main():
    import argparse
    import json
    from pathlib import Path

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", type=Path)
    args = parser.parse_args()
    try:
        value = json.loads(args.case.read_text(encoding="utf-8-sig"))
        if not isinstance(value, dict):
            raise ValueError("Expected a JSON object")
        print(json.dumps(run(value), ensure_ascii=False, indent=2, allow_nan=False))
    except (OSError, ValueError, TypeError, KeyError, AttributeError, IndexError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
