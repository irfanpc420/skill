"""Exercise a real process crash and durable operation recovery using two private SQLite stores."""
from contextlib import closing
import os
from pathlib import Path
import sqlite3
import subprocess
import sys
import tempfile


def worker(folder, point, policy):
    # Both stores are private to this temporary run. Each statement commits separately.
    with closing(sqlite3.connect(folder/"agent.db", isolation_level=None)) as journal, \
            closing(sqlite3.connect(folder/"receiver.db", isolation_level=None)) as receiver:
        journal.execute("CREATE TABLE IF NOT EXISTS ops(k TEXT PRIMARY KEY,state TEXT, receipt INTEGER)")
        receiver.execute("CREATE TABLE IF NOT EXISTS effects(id INTEGER PRIMARY KEY,k TEXT)")
        if policy == "idempotent":
            receiver.execute("CREATE UNIQUE INDEX IF NOT EXISTS once_only ON effects(k)")
        key = "sample-operation"
        row = journal.execute("SELECT state FROM ops WHERE k=?", (key,)).fetchone()
        if row and row[0] == "confirmed":
            return
        if not row:
            journal.execute("INSERT INTO ops VALUES(?, 'prepared', NULL)", (key,))
            if point == "prepared":
                os._exit(73)
        elif row[0] == "sent" and policy == "uncertain":
            return
        journal.execute("UPDATE ops SET state='sent' WHERE k=?", (key,))
        if point == "sent":
            os._exit(73)
        receiver.execute("INSERT OR IGNORE INTO effects(k) VALUES(?)", (key,))
        if point == "committed":
            os._exit(73)
        receipt = receiver.execute("SELECT MAX(id) FROM effects WHERE k=?", (key,)).fetchone()[0]
        journal.execute("UPDATE ops SET state='confirmed',receipt=? WHERE k=?", (receipt, key))
        if point == "confirmed":
            os._exit(73)


def trial(point, policy, resumes):
    with tempfile.TemporaryDirectory() as root:
        folder = Path(root)
        cmd = [sys.executable, "-B", str(Path(__file__).resolve()), "_worker", point, policy]
        # Only the internal child exits abruptly. No external tool calls occur.
        if subprocess.run(cmd, cwd=folder, timeout=15).returncode != 73:
            raise ValueError("Expected simulated interruption")
        for _ in range(resumes):
            worker(folder, None, policy)
        with closing(sqlite3.connect(folder/"receiver.db")) as receiver, \
                closing(sqlite3.connect(folder/"agent.db")) as journal:
            writes, actual = receiver.execute("SELECT COUNT(*),MAX(id) FROM effects").fetchone()
            state, receipt = journal.execute("SELECT state,receipt FROM ops").fetchone()
        confirmed = state == "confirmed"
        return dict(crash_after=point, policy=policy, writes=writes, receipt=receipt,
                    outcome="duplicate" if writes > 1 else "uncertain" if not confirmed else
                    "verified" if writes == 1 and actual == receipt else "inconsistent")


def run(case):
    resumes = case.get("resumes", 2)
    if type(resumes) is not int or not 1 <= resumes <= 10:
        raise ValueError("Invalid resume count")
    policies = case["policies"]
    if (not isinstance(policies, list) or not policies or len(set(policies)) != len(policies)
            or not set(policies) <= {"uncertain", "idempotent", "blind_retry"}):
        raise ValueError("Unknown policies")
    trials = [trial(point, policy, resumes) for policy in policies
                       for point in ("prepared", "sent", "committed", "confirmed")]
    blocked = {p: [r["crash_after"] for r in trials
                   if r["policy"] == p and r["outcome"] != "verified"] for p in policies}
    return {"trials": trials, "unverified_points": blocked,
            "verified_policies": [p for p in policies if not blocked[p]]}


if __name__ == "__main__" and len(sys.argv) == 4 and sys.argv[1] == "_worker":
    if any(Path.cwd().iterdir()):
        sys.exit(2)
    worker(Path.cwd(), sys.argv[2], sys.argv[3])
    sys.exit(0)


def main():
    import argparse
    import json
    from pathlib import Path

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", type=Path)

    args = parser.parse_args()
    try:
        case = json.loads(args.case.read_text(encoding="utf-8-sig"))
        result = run(case)

        print(json.dumps(result, indent=2, allow_nan=False))
    except (KeyError, TypeError, ValueError, OSError, AttributeError, OverflowError, IndexError) as exc:
        if isinstance(exc, KeyError):
            detail = f"Missing key {exc}"
        elif isinstance(exc, FileExistsError):
            detail = "Output exists. Choose a new path"
        elif isinstance(exc, OSError):
            detail = exc.strerror or "File access failed"
        else:
            detail = str(exc) or "Check the input structure"
        clean = "".join(c if c.isprintable() else " " for c in detail)
        parser.error(f"{type(exc).__name__}: {clean[:240]}")


if __name__ == "__main__":
    main()
