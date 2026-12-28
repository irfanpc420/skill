---
name: postgres-query-engineer
description: "Optimize PostgreSQL reads using local EXPLAIN JSON plans, row estimates, loops and temporary I/O. Use for slow joins, sorting, pagination or index design."
---

# PostgreSQL Query Engineer

## Implement and verify

1. Record the query shape, schema, indexes, data distribution, parameters and workload. Preserve a small reproducible dataset containing duplicates and nulls. Remove values and identifiers from plans before sharing.

2. Start with an estimated EXPLAIN (FORMAT JSON). ANALYZE executes the statement, even for writes or functions. Collect EXPLAIN (ANALYZE, BUFFERS, FORMAT JSON) only for reviewed read-only queries in a suitable test environment. Use bounded timeouts.

3. Find the earliest large estimate error in the plan tree. A nested inner scan can have accurate estimates but run thousands of times. Inspect loops and temp blocks. Parent times and buffer counts include descendants, so avoid adding them across nodes.

4. Compare a single change at a time. Test fresh statistics, matching column order in a composite index, or a set-based rewrite. For keyset pagination use a unique tie-breaker and define null ordering. Assess write overhead and lock risk before shipping an index.

5. Use EXCEPT ALL in both directions for unordered results on a stable snapshot. For ordered results compare the full ordered sequence including duplicate ties. Recheck cold and warm parameter distributions and retain a way to revert the query.

## Local analysis

From this skill folder, run `python3 scripts/tool.py examples/case.json` to see the [sample](examples/case.json). For project data use `python3 scripts/tool.py --files plan.json`. Inspect the [source](scripts/tool.py) and [tests](tests/test_tool.py) when adapting the check.

Read a single exported EXPLAIN JSON array. Rows in the output use child index paths. Estimate factors compare rows per loop, while estimated work in milliseconds multiplies actual total time by loops. The example's inner scan has a 50× row discrepancy. Nodes without execution data stay unknown. Parallel worker times can overlap and cannot be interpreted as wall time.

## Delivery

Respect project instructions and existing edits. For implementation requests, make the change in the project, include the regression test and rerun the relevant checks. For review requests, report evidence and locations. Record before and after results, remaining uncertainty and the rollback path. Keep private inputs and generated reports outside the installed skill.

## Test the investigation threshold

Compare 199 and 200 actual rows with a 20-row estimate at the root. Only the latter reaches the tenfold review threshold. Inspect the earliest divergent child and compare representative parameter distributions before changing an index. Record actual loop counts and avoid adding inclusive parent and child timing.

## Separate repeated work and buffer activity

Review `rows_across_loops` against `shared_reads`. Actual Rows is a per-loop average while buffer counters already span loops. Keep each node separate because parent counters can include children. A shared read can be served from the OS cache. A null hit fraction indicates missing counters or zero accesses.

Run the [decision tests](tests/test_decision.py) with `python3 -B -m unittest discover -s tests -p test_decision.py -v` from this skill directory.

## Local exercise

Add 90 shared hit blocks and 10 reads to the sample Bitmap Heap Scan. Explain the total rows and hit ratio.

**Expected evidence** · Show 1000 rows across 20 loops and 90 percent hits. Keep reads at ten. Avoid summing parent and child timings.
