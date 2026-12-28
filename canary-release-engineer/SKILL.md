---
name: canary-release-engineer
description: "Evaluate canary deployments against control traffic using absolute error limits, relative changes, sample requirements and consecutive windows."
---

# Canary Release Engineer

1. Define one success event and denominator for both cohorts. Use disjoint users where possible, the same observation interval and equivalent regions and endpoints. Exclude incomplete windows. Verify deployment labels against the actual serving version.
2. Set a minimum volume, absolute error ceiling, absolute allowed increase and required consecutive intervals before examining results. Never pool windows across a rollback or a version change.
3. Run the offline review. For low traffic extend the observation period. If both arms degrade, inspect shared dependencies. For a candidate-only change isolate endpoint and region, then inspect representative failures.
4. Treat rollback_review as an operator decision. Check schema compatibility and in-flight jobs before reverting. Verify recovery with fresh windows. For advance_review check latency, saturation and business metrics independently. Keep deployment actions separate from analysis.

## Reproduce and verify

Use Python 3.10+ with the standard library. Run `python3 scripts/tool.py examples/case.json` from this folder. Read the [example](examples/case.json) and [boundary tests](tests/test_tool.py) before adapting the [tool](scripts/tool.py) to project data.

Use integer start and end times in the same unit for ordered half-open intervals. Each arm reports requests and errors. Policies use fractions. A max_increase of 0.02 means two percentage points. The tool uses separate Wilson bounds with z = 1.96. It flags a breach when the candidate lower bound exceeds the ceiling or exceeds the control upper bound by more than the allowance. Clear requires both worst-case comparisons to fit. Other cases hold.

Gaps reset consecutive counts. A previous stop stays visible. The sample triggers its second breach at 180. These bounds are a screening rule. They do not provide a joint confidence guarantee under repeated checks, correlated requests or selection bias. The tool cannot deploy or roll back a service.

Return a minimal reproduction, the change or decision, the exact verification command and remaining uncertainty. Keep private input files outside the installed skill.

## Explain a held rollout

Trace `clear_streak` and `breach_streak` next to `gap_before`. A telemetry gap interrupts consecutive evidence. Restore the missing window or restart the streak. Use `observed_delta` for triage only and retain the uncertainty checks. An earlier stop remains latched after subsequent clear windows.

Run the [decision tests](tests/test_decision.py) with `python3 -B -m unittest discover -s tests -p test_decision.py -v` from this skill directory.

## Local exercise

Introduce a one-unit telemetry gap before the last window. Compare the recommendation against the contiguous example.

**Expected evidence** · The gap restarts the breach streak at one and changes rollback review to hold. Preserve raw counts.
