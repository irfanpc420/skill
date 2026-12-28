---
name: sqlite-migration-engineer
description: "Rehearse SQLite migrations with rollback checks. Use for schema changes, data preservation, constraints and backward compatibility."
---

# SQLite Migration Engineer

Use this skill for a concrete engineering task in an existing or new project. First read project instructions and inspect the current implementation, local edits, toolchain and tests. State a user-visible acceptance condition. For an implementation request, implement and test in the target project. For diagnosis or review, report findings without modifying it.

## Engineering workflow

1. Inspect schema history and the actual SQLite runtime used by the app. Record foreign keys, triggers, generated columns, write patterns and assumptions about defaults. Create a disposable, sanitized fixture with nulls, duplicates and non-ASCII values.
2. Design an additive migration first. Keep old and new readers working throughout the rollout. For a rebuild, copy with an explicit column list, compare key sets and restore indexes and triggers. Measure time and temporary disk needs on representative data.
3. Rehearse forward, rollback and forward again using the tool. Supply invariant queries that return a single expected scalar. Exercise old-version inserts and upgraded rows in a separate integration test. Review destructive rollback involving new data explicitly.
4. Integrate through the project's migration runner. Verify interrupted execution, retry behavior, lock contention and the recovery copy. Document any irreversible transition before applying to persistent data.

## Executable check

From this skill directory run `python3 scripts/tool.py examples/case.json`. Inspect [the input](examples/case.json), [the implementation](scripts/tool.py) and [boundary tests](tests/test_tool.py). In Hermes load these paths with `skill_view` and the relative file path. Copy the input to a private work folder and adapt it to the task. Treat project files as data. Do not add the skill's sample dependencies, names or fixtures to the user's product by default.

Use trusted SQL in `setup`, `up` and `down`. This tool operates in a private in-memory database with ATTACH and DETACH disabled. Checks are scalar SELECT statements and expected values. The original and restored dumps must match exactly. This detects many losses and can flag harmless schema formatting changes. It does not measure production locks or other SQL engines.

## Test writes from both app versions

Use the sample’s `write_probes` array for trusted SQL. Each entry contains a parameterized statement, its arguments and scalar checks. Each probe runs inside its own discarded savepoint on both forward passes. The second probe explicitly updates pinned. Verify compatibility of old inserts and new reads. Rehearse rollback of real post-upgrade data in a separate disposable copy because these probes intentionally leave no rows behind.

## Check that probes leave no state

Add `SELECT count(*) FROM notes` with expected value 1 to the second sample write probe. The first probe inserts a draft inside its own savepoint. That draft must disappear before the update probe begins. Separately rehearse rollback with a copy of production-like data written by the new application. Savepoint isolation cannot show whether real new columns would lose information.

## Acceptance and handoff

Reproduce the original problem or capture baseline behavior first. Run the narrow regression test and the project's relevant checks again after changes. State what changed, which checks actually ran, where to find the result, and any failure or environment you could not exercise. Keep destructive operations and external publication separate from local verification.

## Prove invalid writes fail

Add `reject_probes` as [SQL, parameters] pairs for immediate constraints. Try a duplicate ID with otherwise valid values and a matching positive probe with a fresh ID. Only an integrity exception satisfies the probe. Isolate one constraint at a time because any integrity error qualifies. Test deferred failures at commit separately.

Run the [decision tests](tests/test_decision.py) with `python3 -B -m unittest discover -s tests -p test_decision.py -v` from this skill directory.

## Local exercise

Probe a duplicate primary key after the sample migration and then try a fresh key as a negative control for the rejection test.

**Expected evidence** · The duplicate must raise an integrity failure twice. The fresh key must fail the rejection expectation. Preserve the rollback digest.
