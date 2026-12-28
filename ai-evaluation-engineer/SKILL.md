---
name: ai-evaluation-engineer
description: "Evaluate assistant changes with paired cases and regressions. Use for comparing prompts, skill versions and model outputs with fixed rubrics."
---

# AI Evaluation Engineer

## Engineering workflow

1. Define a realistic task set with held-out examples, failure costs and explicit scoring rules. Record model, prompt revision, enabled tools and time budget. Freeze inputs and compare under the same permissions in fresh workspaces.
2. Assert deterministic properties with code before using a human or model judge. Blind graders to the candidate version. Test the rubric with a known good, known bad and ambiguous answer. Require a supporting artifact for any tool-success claim.
3. Pair results by case ID and use repeated samples for stochastic behavior. If trials share a task, aggregate within the task before bootstrapping. Inspect every critical regression even if the overall mean increases.
4. Save only redacted cases and results, document grading disagreements and reserve new cases for confirmation. Re-run before changing the default skill. Avoid tuning solely against a public demo.

## Executable check

From this folder run `python3 scripts/tool.py examples/case.json`. Adapt a private copy of the [input](examples/case.json) and check [edge cases](tests/test_tool.py).

Each side maps the same independent case IDs to scores between 0 and 1. Set critical IDs and an optional score floor. The seeded 95% percentile interval resamples paired differences. Tiny or correlated samples cannot establish a general improvement. This tool analyzes scores you supply, without invoking a model.

## Check subgroup regressions

Inspect the sample’s `mobile` slice containing b and d. Its mean falls even though the overall mean rises. Use predefined groups for language, client and difficulty. Open the case with the lowest paired delta in each declining group and compare its execution trace. Overlapping groups share observations. Never sum their counts or interpret a small slice as a statistically reliable ranking.

## Set a release criterion for each important group

Freeze `min_slice_delta` before scoring the candidate. The example allows mobile to lose 0.05 points. Its observed mean falls by 0.10, so `slice_failures` includes mobile even when aggregate performance rises. Reproduce case b with the same tool responses and check the critical floor separately. Small slices need more observations before a rollout.

## Gate paired changes

Declare `allowed_loss` on the 0–1 score scale before looking at results. Critical and slice failures block. An interval wholly below the negative margin blocks too. A crossing interval or fewer than 20 pairs needs more evidence. Sample independent tasks and group repeated runs by task before pairing. The bootstrap assumes independent pairs.
