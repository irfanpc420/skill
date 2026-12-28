---
name: offline-sync-engineer
description: "Build local-first sync flows with durable edits, three-way merge, tombstones and recoverable conflicts. Use when reconnecting loses work or concurrent changes overwrite records."
---

# Offline Sync Engineer

## Implement and verify

1. Trace one edit from the screen to local storage, pending operation, server acknowledgement and the next pull. Reproduce the loss with two clients at the same version. Save a common immutable base and independent local and remote snapshots.

2. Persist each local edit with an outbox record in one transaction. Give it a stable operation ID and the base revision. Retry timeouts with that ID. After a lost response, re-read server state before rebasing.

3. Use a conditional write against the observed server revision. Merge independent changes and surface overlaps with enough context for a person to decide. Keep explicit deletion tombstones until all supported clients can observe them. Distinguish a missing value from null.

4. Store the next cursor atomically with the applied page. Crash the client before and after commit, redeliver pages out of order and reject stale acknowledgements. Verify that the outbox retires once and drafts survive restart.

5. Test two writers, a deleted record edited offline, an empty array and a second reconnect after conflict resolution. Count pending edits and conflicts without logging user content.

## Local analysis

From this skill folder, run `python3 scripts/tool.py examples/case.json` to see the [sample](examples/case.json). For project data use `python3 scripts/tool.py --files base.json local.json remote.json`. Inspect the [source](scripts/tool.py) and [tests](tests/test_tool.py) when adapting the check.

Supply three JSON objects for one record. Nested objects merge by key. Arrays are atomic. Conflict paths use JSON Pointer escaping. A conflict withholds the merged document and returns affected paths only. In the sample both sides changed the same title. Resolve it deliberately and rerun with the same base before attempting a conditional write.

## Delivery

Respect project instructions and existing edits. For implementation requests, make the change in the project, include the regression test and rerun the relevant checks. For review requests, report evidence and locations. Record before and after results, remaining uncertainty and the rollback path. Keep private inputs and generated reports outside the installed skill.

## Test commutativity and replay

In a copy of the example set the remote title back to Draft. Expect Review, local rank 2 and the remote team tag. Swap the clients and repeat, then merge the resolved result again with the same base. Require identical output for this disjoint-edit case. Reintroduce the title conflict and verify the storage layer keeps both revisions until resolution.

## Apply reviewed conflict decisions

For a frozen set of three snapshots, supply `resolutions` by JSON Pointer, for example {"/title":"local"}. Choosing the missing side preserves deletion. Unresolved conflicts withhold the document. Regenerate decisions after any revision change because the same path may contain new values. Enforce revision checks when saving.

Run the [decision tests](tests/test_decision.py) with `python3 -B -m unittest discover -s tests -p test_decision.py -v` from this skill directory.

## Local exercise

Resolve the sample title in favor of local. Repeat after remote has independently returned to Draft using the same resolution.

**Expected evidence** · Preserve rank 2 and the team tag in the first run. Reject the stale decision in the second.
