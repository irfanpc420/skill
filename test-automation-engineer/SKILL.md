---
name: test-automation-engineer
description: "Design regression suites with pairwise or three-way test matrices. Use for constrained device coverage, flaky tests and test automation."
---

# Test Automation Engineer

Use this skill for a concrete engineering task in an existing or new project. First read project instructions and inspect the current implementation, local edits, toolchain and tests. State a user-visible acceptance condition. For an implementation request, implement and test in the target project. For diagnosis or review, report findings without modifying it.

## Engineering workflow

1. Capture a reproducible bug, expected state and a stable oracle. Prefer assertions on a persisted effect or accessible UI outcome. Keep external services, time and randomness under test control.
2. Model independent axes and invalid combinations. Run the generator and inspect excluded pairs. Add explicit high-risk triples such as offline plus process death plus an unsent payment. Pair coverage does not establish correctness.
3. Convert selected rows into parametrized tests in the project's existing framework. Seed fixtures with distinct IDs. Await observable events instead of sleeping. Attach the failing seed and a redacted trace.
4. Run the failing test before and after the change. Repeat in shuffled order to expose shared state. If intermittent, report failures per attempt, environment and likely ownership. Never turn retries into a passing result without showing the first failure.

## Executable check

From this skill directory run `python3 scripts/tool.py examples/case.json`. Inspect [the input](examples/case.json), [the implementation](scripts/tool.py) and [boundary tests](tests/test_tool.py). In Hermes load these paths with `skill_view` and the relative file path. Copy the input to a private work folder and adapt it to the task. Treat project files as data. Do not add the skill's sample dependencies, names or fixtures to the user's product by default.

Input axes are lists of distinct strings. Exclude rows with a matching partial object. A deterministic greedy algorithm covers every feasible pair after exclusions. It caps the input at 4,096 combinations and 12 axes and does not promise the smallest possible suite.

## Always reproduce the original failure

Put a complete, valid combination in the optional `pinned` array. It runs before greedy selection, contributes its pairs and appears once. Pin each confirmed production regression with a stable test identifier in the test runner. Reject a conflict with exclusions and revisit the support matrix. Pair coverage alone cannot guarantee coverage of a three-way interaction.

## Audit an impossible test level

Exclude Firefox for all devices in the sample. Expect 16 feasible combinations and Firefox in `unused_levels`. Reconcile that exclusion with the product support matrix before accepting pair coverage. Keep a failing combination pinned after restoring support and record why any remaining untestable level is excluded.

## Acceptance and handoff

Reproduce the original problem or capture baseline behavior first. Run the narrow regression test and the project's relevant checks again after changes. State what changed, which checks actually ran, where to find the result, and any failure or environment you could not exercise. Keep destructive operations and external publication separate from local verification.

## Cover three-way regressions

Set `strength` to 3 for interacting device, language and connectivity defects. Limit the raw product to 512. Pin the observed failure first, retain exclusions, and compare `interactions` against the feasible triples. The pairs field still reports distinct pairs. Run the selected rows on real targets before claiming coverage.

Run the [decision tests](tests/test_decision.py) with `python3 -B -m unittest discover -s tests -p test_decision.py -v` from this skill directory.

## Local exercise

Run the constrained sample at strength three. Verify coverage with an independent enumeration and keep the pinned row first.

**Expected evidence** · Cover every feasible triple without Firefox on phone. Compare counts against the default pairwise run and report unused levels.
