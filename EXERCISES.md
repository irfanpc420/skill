# Skill Hub field exercises

This is the evaluator's copy. Keep it out of the agent workspace. Use `python3 hub.py drill NAME` to print a task alone. Add `--answers` to see grading criteria or `--check` to rerun decision tests from a fresh installation. Use a new input for a blind comparison because the public examples and tests still illustrate intended behavior.

## [A/B Test Analyst](ab-test-analyst/SKILL.md)

Compare the result against thresholds of 3 and 10 percentage points as a sensitivity exercise. Then change only the planned treatment share to 0.70.

**Expected evidence** · Lift is 15 points with a 95% interval about 5.51 to 24.11. The first threshold clears, the second is inconclusive and the changed allocation triggers a hold.

[Decision tests](ab-test-analyst/tests/test_decision.py) · `python3 hub.py drill ab-test-analyst --check`

## [Accessibility Engineer](accessibility-engineer/SKILL.md)

Give a listbox id x, aria-owns "x x" and aria-activedescendant "a b". Reproduce and repair the references.

**Expected evidence** · Show self-ownership, repeated ownership, multiple active IDs and two missing targets. Verify one active option and no repeated IDs after repair.

[Decision tests](accessibility-engineer/tests/test_decision.py) · `python3 hub.py drill accessibility-engineer --check`

## [Agent Recovery Engineer](agent-recovery-engineer/SKILL.md)

Compare the three bundled retry policies when the receiver committed before the reply was lost.

**Expected evidence** · Show one confirmed write with receiver deduplication, two writes with blind retry and one unresolved write with the uncertain policy.

[Decision tests](agent-recovery-engineer/tests/test_decision.py) · `python3 hub.py drill agent-recovery-engineer --check`

## [Agent Routing Engineer](agent-routing-engineer/SKILL.md)

Repair the silent offline case, then expose an extra browser tool on the denied request.

**Expected evidence** · First the offline regression clears. The extra tool then forces a hold even though calc is present.

[Decision tests](agent-routing-engineer/tests/test_decision.py) · `python3 hub.py drill agent-routing-engineer --check`

## [Agent Tool Engineer](agent-tool-engineer/SKILL.md)

Close the lookup argument object to additional fields, then insert an extra key in just the second call. Keep both replies.

**Expected evidence** · Report argument_schema even though both IDs match. Removing that key restores a valid transcript without invoking either call.

[Decision tests](agent-tool-engineer/tests/test_decision.py) · `python3 hub.py drill agent-tool-engineer --check`

## [AI Evaluation Engineer](ai-evaluation-engineer/SKILL.md)

Explain why the sample benchmark should block a release despite its mean improvement. Repeat with both candidate scores and baseline scores identical and no critical tasks.

**Expected evidence** · Show b and the mobile slice failing first. Four tied pairs leave the second decision inconclusive.

[Decision tests](ai-evaluation-engineer/tests/test_decision.py) · `python3 hub.py drill ai-evaluation-engineer --check`

## [Android 3D Game Developer](android-3d-game-developer/SKILL.md)

Replay the bundled CSV at 60 FPS and replace only the 80 ms stall with 16 ms. Compare the tail and identify what still misses budget.

**Expected evidence** · Tail FPS moves from 12.5 to 25. The 18 and 40 ms frames still exceed budget. Both tail samples contain one frame.

[Decision tests](android-3d-game-developer/tests/test_decision.py) · `python3 hub.py drill android-3d-game-developer --check`

## [Android Compose Developer](android-compose-developer/SKILL.md)

Set Ready as the reducer goal. Remove the Retry transition and replay a fresh trace without the Retry event.

**Expected evidence** · Show Failed entering the trapped set. Restore Retry and demonstrate the Retry, Success recovery path.

[Decision tests](android-compose-developer/tests/test_decision.py) · `python3 hub.py drill android-compose-developer --check`

## [Android Frame Engineer](android-frame-engineer/SKILL.md)

Replay the same sample dump with and without the FrameDeadline column name at 60 Hz.

**Expected evidence** · Three of four measured frames miss deadline. Two of four estimates miss. Retain the flagged exclusion and explain the change of basis.

[Decision tests](android-frame-engineer/tests/test_decision.py) · `python3 hub.py drill android-frame-engineer --check`

## [Android Localization Engineer](android-localization-engineer/SKILL.md)

Require the few quantity in the example resource review and preserve the supplied receipt formatting bug.

**Expected evidence** · Report both a missing quantity and a signature mismatch. Fix both without changing the argument positions used by callers.

[Decision tests](android-localization-engineer/tests/test_decision.py) · `python3 hub.py drill android-localization-engineer --check`

## [Android Root Guide](android-root-guide/SKILL.md)

Add a yellow verified boot observation to the supplied locked ADB sample. Compare it against Fastboot offline.

**Expected evidence** · Hold for custom trust review despite consistent lock bits. Show that neither comparison establishes device identity. Perform no device changes.

[Decision tests](android-root-guide/tests/test_decision.py) · `python3 hub.py drill android-root-guide --check`

## [Android Startup Engineer](android-startup-engineer/SKILL.md)

Set median and p90 increase caps to 50 and 39 ms respectively in the startup benchmark.

**Expected evidence** · Only the tail breaches. Explain the 49 ms median and 40 ms p90 increases and the sensitivity of seven runs.

[Decision tests](android-startup-engineer/tests/test_decision.py) · `python3 hub.py drill android-startup-engineer --check`

## [API Contract Engineer](api-contract-engineer/SKILL.md)

In the sample 201 response add an inline JSON object that requires id only before the change. Keep the existing input change.

**Expected evidence** · Name the lost id guarantee and new required currency separately. Provide minimal old request and new response examples that expose both risks.

[Decision tests](api-contract-engineer/tests/test_decision.py) · `python3 hub.py drill api-contract-engineer --check`

## [Artifact Reproducibility Engineer](artifact-reproducibility-engineer/SKILL.md)

Restore executable permissions, then align timestamps. Finally change the content label only.

**Expected evidence** · The mode change is material. After restoring mode only time differs. Equal size does not hide the new content identifier.

[Decision tests](artifact-reproducibility-engineer/tests/test_decision.py) · `python3 hub.py drill artifact-reproducibility-engineer --check`

## [Backup Restore Auditor](backup-restore-auditor/SKILL.md)

Add a successful balance check and finish verification at 1560. Then remove one second of log coverage.

**Expected evidence** · A 360 second recovery and 100 second loss meet the limits. A discontinuous delta makes loss unknown.

[Decision tests](backup-restore-auditor/tests/test_decision.py) · `python3 hub.py drill backup-restore-auditor --check`

## [Browser Interaction Engineer](browser-interaction-engineer/SKILL.md)

Use the local draft editor. Fill a second field that silently resets Title just before Save. Enable guard_fills.

**Expected evidence** · Stop at pre_click without submitting or logging field contents. Fix the reset and demonstrate one confirmed save.

[Decision tests](browser-interaction-engineer/tests/test_decision.py) · `python3 hub.py drill browser-interaction-engineer --check`

## [Canary Release Engineer](canary-release-engineer/SKILL.md)

Introduce a one-unit telemetry gap before the last window. Compare the recommendation against the contiguous example.

**Expected evidence** · The gap restarts the breach streak at one and changes rollback review to hold. Preserve raw counts.

[Decision tests](canary-release-engineer/tests/test_decision.py) · `python3 hub.py drill canary-release-engineer --check`

## [CI Pipeline Engineer](ci-pipeline-engineer/SKILL.md)

Extend unit to 80 seconds. Explain why optimizing just browser may leave the unrestricted schedule unchanged.

**Expected evidence** · Show both tied jobs at zero slack and an unrestricted path of 130 seconds. Separate runner queueing from dependencies.

[Decision tests](ci-pipeline-engineer/tests/test_decision.py) · `python3 hub.py drill ci-pipeline-engineer --check`

## [CLI Tool Developer](cli-tool-developer/SKILL.md)

Default amount to zero for paid records. Supply one missing amount, one explicit null and an unpaid record.

**Expected evidence** · Show zero, null and exclusion respectively. Check the same projection through JSONL and the in-memory function.

[Decision tests](cli-tool-developer/tests/test_decision.py) · `python3 hub.py drill cli-tool-developer --check`

## [Cohort Retention Analyst](cohort-retention-analyst/SKILL.md)

Reconcile day 7 and day 14. Add a second edit for one existing returning user on the same day under a new event ID.

**Expected evidence** · Day 7 has 19 of 56 eligible. Day 14 has no eligible users and its rate is null. The additional edit changes event totals but leaves the return count unchanged.

[Decision tests](cohort-retention-analyst/tests/test_decision.py) · `python3 hub.py drill cohort-retention-analyst --check`

## [Connection Pool Engineer](connection-pool-engineer/SKILL.md)

Double the per-process pool size and compare timeouts with fleet headroom.

**Expected evidence** · The single slot times out one arrival. Two slots eliminate the timeout but exceed the available five connections by one.

[Decision tests](connection-pool-engineer/tests/test_decision.py) · `python3 hub.py drill connection-pool-engineer --check`

## [Context Budget Engineer](context-budget-engineer/SKILL.md)

Lower the context limit to 1149 and then increase it by one. Explain the difference in the selected blocks.

**Expected evidence** · At 1149 mandatory input is one token over budget. At 1150 rules, call and now fit together, and old stays out.

[Decision tests](context-budget-engineer/tests/test_decision.py) · `python3 hub.py drill context-budget-engineer --check`

## [Conversion Funnel Engineer](conversion-funnel-engineer/SKILL.md)

Identify the largest absolute stage loss. Shorten the window from 48 hours to one hour. Reconcile the new eligible population and completions.

**Expected evidence** · Baseline counts are 120, 96, 64 and 44. Activation loses 32. One hour makes the late visitor eligible. Seven of 121 qualify as finishers because publishes must occur before minute 60.

[Decision tests](conversion-funnel-engineer/tests/test_decision.py) · `python3 hub.py drill conversion-funnel-engineer --check`

## [Data Lineage Engineer](data-lineage-engineer/SKILL.md)

Add a direct orders input to board, then create a cycle through daily.

**Expected evidence** · The witness shortens to orders then board but daily still precedes board. A cycle blocks the build.

[Decision tests](data-lineage-engineer/tests/test_decision.py) · `python3 hub.py drill data-lineage-engineer --check`

## [Data Pipeline Engineer](data-pipeline-engineer/SKILL.md)

Reconcile the example sales CSV and explain why summing every numeric-looking cell would overstate the load.

**Expected evidence** · Show two accepted rows, quantity 5 and price column sum 10.54. Identify the duplicate and invalid decimal. Keep price sum separate from revenue.

[Decision tests](data-pipeline-engineer/tests/test_decision.py) · `python3 hub.py drill data-pipeline-engineer --check`

## [Dependency Review Engineer](dependency-review-engineer/SKILL.md)

Compare two local npm v3 package entries with the same version and a removed integrity value.

**Expected evidence** · Flag integrity removal and source drift without fetching packages. Verify the unchanged pair is quiet.

[Decision tests](dependency-review-engineer/tests/test_decision.py) · `python3 hub.py drill dependency-review-engineer --check`

## [Design System Engineer](design-system-engineer/SKILL.md)

Override paper with #101112 for a night theme. Find a formerly readable foreground and repair its alias without altering the day theme.

**Expected evidence** · Identify ink on surface as a regression, verify its unrounded threshold and return the updated theme tokens for both platforms.

[Decision tests](design-system-engineer/tests/test_decision.py) · `python3 hub.py drill design-system-engineer --check`

## [Effect Journal Auditor](effect-journal-auditor/SKILL.md)

Complete the interrupted save using a receiver receipt. Resolve a fresh reference, then replay the dispatch once.

**Expected evidence** · A receipt alone leaves a stale reference finding. A fresh observation clears it. A second dispatch reopens the hold.

[Decision tests](effect-journal-auditor/tests/test_decision.py) · `python3 hub.py drill effect-journal-auditor --check`

## [Event Log Auditor](event-log-auditor/SKILL.md)

Move the cutoff to April 25 at midnight UTC. Determine which validation rule changes and explain how you would investigate it.

**Expected evidence** · Baseline accepts 466 observations with two retries and one excluded row. The later cutoff includes the last signup but the idle tail exceeds 48 hours. Status changes to hold.

[Decision tests](event-log-auditor/tests/test_decision.py) · `python3 hub.py drill event-log-auditor --check`

## [Excel Formula Auditor](excel-formula-auditor/SKILL.md)

Find a constant and a divergent calculation in the sales column. Repair a copy using the approved first formula.

**Expected evidence** · C3 is hardcoded and C4 uses addition. Both fill defects disappear after translation. Missing caches remain unverified.

[Decision tests](excel-formula-auditor/tests/test_decision.py) · `python3 hub.py drill excel-formula-auditor --check`

## [Excel Model Studio](excel-model-studio/SKILL.md)

Build a model with a fixed plan and three volume scenarios. Switch Base to High and explain which totals move.

**Expected evidence** · Base forecast is 4350 against 6375. The plan stays fixed. Confirm the sensitivity centre equals profit after recalculation.

[Decision tests](excel-model-studio/tests/test_decision.py) · `python3 hub.py drill excel-model-studio --check`

## [Excel Reconciliation Engineer](excel-reconciliation-engineer/SKILL.md)

Match the two example ledgers within one cent, then set tolerance to zero and compare exceptions.

**Expected evidence** · ID 004 remains ambiguous despite equal sums. ID 001 moves from tolerance to amount. The signed difference stays at -1806 cents.

[Decision tests](excel-reconciliation-engineer/tests/test_decision.py) · `python3 hub.py drill excel-reconciliation-engineer --check`

## [Feature Flag Engineer](feature-flag-engineer/SKILL.md)

Correct the exact boundary and turn off all observed decisions. Then inspect subject stability.

**Expected evidence** · Both decisions should be off. A bucket change from 1000 to 999 is still recorded after fixing the enabled values.

[Decision tests](feature-flag-engineer/tests/test_decision.py) · `python3 hub.py drill feature-flag-engineer --check`

## [Flaky Test Analyst](flaky-test-analyst/SKILL.md)

Change the retry to fail as well. Remove the first attempt from the original run.

**Expected evidence** · The retry no longer masks a failure. An attempt numbered two alone is rejected.

[Decision tests](flaky-test-analyst/tests/test_decision.py) · `python3 hub.py drill flaky-test-analyst --check`

## [Forecast Backtest Analyst](forecast-backtest-analyst/SKILL.md)

Identify the horizon that got worse and move its training cutoff beyond the forecast origin.

**Expected evidence** · The second horizon adds two units of error and has undefined WAPE. The pooled improvement cannot justify a leaked cutoff.

[Decision tests](forecast-backtest-analyst/tests/test_decision.py) · `python3 hub.py drill forecast-backtest-analyst --check`

## [Frontend Performance Engineer](frontend-performance-engineer/SKILL.md)

Cap the example at three requests overall and zero images. Keep the unknown image body size.

**Expected evidence** · Report the total request count within budget and the image count over budget. Total bytes remain incomplete.

[Decision tests](frontend-performance-engineer/tests/test_decision.py) · `python3 hub.py drill frontend-performance-engineer --check`

## [glTF Performance Engineer](gltf-performance-engineer/SKILL.md)

Compare both example scenes. Identify the mesh that should get the first LOD experiment and explain repeated use.

**Expected evidence** · Scene zero charges ten triangles and two primitive submissions to mesh zero. Scene one charges two triangles to mesh one.

[Decision tests](gltf-performance-engineer/tests/test_decision.py) · `python3 hub.py drill gltf-performance-engineer --check`

## [HTTP Retry Engineer](http-retry-engineer/SKILL.md)

Set the budget to 949 ms. Then restore it and make the operation an unsafe write with a timeout.

**Expected evidence** · A 700 ms server wait leaves too little room at 949 ms. An unsafe write requires reconciliation even with time left.

[Decision tests](http-retry-engineer/tests/test_decision.py) · `python3 hub.py drill http-retry-engineer --check`

## [Inventory Ledger Auditor](inventory-ledger-auditor/SKILL.md)

Attempt another four-unit shipment with a different ID. Replay the original shipment as well.

**Expected evidence** · Two units remain reserved. The four-unit overdraw and repeated event are rejected without reducing the final count of five.

[Decision tests](inventory-ledger-auditor/tests/test_decision.py) · `python3 hub.py drill inventory-ledger-auditor --check`

## [Job Queue Engineer](job-queue-engineer/SKILL.md)

Keep only enqueue and first claim in the example, renew generation one at time four and inspect snapshots at five and nine.

**Expected evidence** · The timer moves to nine. At nine the job is ready and the old lease has no future timer.

[Decision tests](job-queue-engineer/tests/test_decision.py) · `python3 hub.py drill job-queue-engineer --check`

## [Keyboard Focus Engineer](keyboard-focus-engineer/SKILL.md)

Repair the escape, then remove both backward navigation events.

**Expected evidence** · The forward wrap should focus cancel. Removing reverse events leaves two untested transitions even when the remaining observations match.

[Decision tests](keyboard-focus-engineer/tests/test_decision.py) · `python3 hub.py drill keyboard-focus-engineer --check`

## [LLM Cache Engineer](llm-cache-engineer/SKILL.md)

Estimate total prompt reuse in the bundled OpenRouter example while preserving missing telemetry.

**Expected evidence** · Show coverage of 4400/5900 and bounds of 1600/5900 to 3100/5900. Identify the simultaneous route and prefix changes.

[Decision tests](llm-cache-engineer/tests/test_decision.py) · `python3 hub.py drill llm-cache-engineer --check`

## [Localization Catalog Engineer](localization-catalog-engineer/SKILL.md)

Repair the greeting and remove its parent's count. Check the regional report.

**Expected evidence** · The regional count is inherited until the parent key is removed. Both locales then lack count even with a valid greeting.

[Decision tests](localization-catalog-engineer/tests/test_decision.py) · `python3 hub.py drill localization-catalog-engineer --check`

## [Markdown Fidelity Engineer](markdown-fidelity-engineer/SKILL.md)

Repair the inline expression, test the emoji with a one-unit limit and then request a second copy of the expression.

**Expected evidence** · The corrected expression must retain both stars. An emoji occupies two UTF-16 units. One expression cannot satisfy two ordered checks.

[Decision tests](markdown-fidelity-engineer/tests/test_decision.py) · `python3 hub.py drill markdown-fidelity-engineer --check`

## [MCP Server Developer](mcp-server-developer/SKILL.md)

Discover the text tool, call it with Café and then send 10001 characters over local stdio.

**Expected evidence** · The first result has four code points and five bytes in both representations. The second is a tool error without successful structured output.

[Decision tests](mcp-server-developer/tests/test_decision.py) · `python3 hub.py drill mcp-server-developer --check`

## [Migration Rollout Engineer](migration-rollout-engineer/SKILL.md)

Remove old from live and retain it for rollback. Then remove a from new writes.

**Expected evidence** · A dual writer supports the old rollback reader, but a new writer of b alone leaves a stale for rollback.

[Decision tests](migration-rollout-engineer/tests/test_decision.py) · `python3 hub.py drill migration-rollout-engineer --check`

## [Model Routing Analyst](model-routing-analyst/SKILL.md)

Hide one trial price, restore it and remove the trial's read task. Compare the result with the full fixture.

**Expected evidence** · The free trial wins one paired task initially. An unknown price or an omitted task eliminates the trial and the critical failure still excludes the baseline.

[Decision tests](model-routing-analyst/tests/test_decision.py) · `python3 hub.py drill model-routing-analyst --check`

## [Multi-Agent Scheduler](multi-agent-scheduler/SKILL.md)

Compare two workers sharing a schema reservation with two workers editing independent generated outputs. Then introduce a cycle.

**Expected evidence** · Sharing the schema takes 12 seconds. Independent outputs take 9 with this tie-breaker. A dependency cycle must be rejected.

[Decision tests](multi-agent-scheduler/tests/test_decision.py) · `python3 hub.py drill multi-agent-scheduler --check`

## [Observability Engineer](observability-engineer/SKILL.md)

Slide the example cache span start from 45 to 75 ms while keeping the end fixed.

**Expected evidence** · Parallel duration falls from 30 to zero. Coverage stays 90 ms and peak direct children drops from two to one.

[Decision tests](observability-engineer/tests/test_decision.py) · `python3 hub.py drill observability-engineer --check`

## [Offline Sync Engineer](offline-sync-engineer/SKILL.md)

Resolve the sample title in favor of local. Repeat after remote has independently returned to Draft using the same resolution.

**Expected evidence** · Preserve rank 2 and the team tag in the first run. Reject the stale decision in the second.

[Decision tests](offline-sync-engineer/tests/test_decision.py) · `python3 hub.py drill offline-sync-engineer --check`

## [Offline Web Engineer](offline-web-engineer/SKILL.md)

Use the first public snapshot hashes as the baseline. Rebuild unchanged and then change only the stylesheet in a temporary copy.

**Expected evidence** · First delta is zero. Second delta identifies only the stylesheet and changes the worker version. Confirm a network-disabled reload.

[Decision tests](offline-web-engineer/tests/test_decision.py) · `python3 hub.py drill offline-web-engineer --check`

## [Pagination Contract Engineer](pagination-contract-engineer/SKILL.md)

Remove the repeated boundary item and point the last cursor back to n.

**Expected evidence** · The duplicate disappears, but the cursor cycle and nonterminal chain still prevent completion.

[Decision tests](pagination-contract-engineer/tests/test_decision.py) · `python3 hub.py drill pagination-contract-engineer --check`

## [PostgreSQL Query Engineer](postgres-query-engineer/SKILL.md)

Add 90 shared hit blocks and 10 reads to the sample Bitmap Heap Scan. Explain the total rows and hit ratio.

**Expected evidence** · Show 1000 rows across 20 loops and 90 percent hits. Keep reads at ten. Avoid summing parent and child timings.

[Decision tests](postgres-query-engineer/tests/test_decision.py) · `python3 hub.py drill postgres-query-engineer --check`

## [Power Query Engineer](power-query-engineer/SKILL.md)

Combine the two differently ordered CSV files. Duplicate the north invoice in the south file in a temporary copy.

**Expected evidence** · The clean inputs give two text invoice IDs. The modified copy fails before M export. Check SourceFile and the typed column list.

[Decision tests](power-query-engineer/tests/test_decision.py) · `python3 hub.py drill power-query-engineer --check`

## [PowerPoint Layout Auditor](powerpoint-layout-auditor/SKILL.md)

Repair the sample boxes and keep the smallest type at or above 12 points.

**Expected evidence** · Identify a title and body intersection, a small body and an off-slide footer. Show an empty findings list after repair.

[Decision tests](powerpoint-layout-auditor/tests/test_decision.py) · `python3 hub.py drill powerpoint-layout-auditor --check`

## [PowerPoint Story Studio](powerpoint-story-studio/SKILL.md)

Build the sample review. Add a seventh period with forecast 5 and plan 6, then inspect the native chart and notes.

**Expected evidence** · The deck grows from four to five slides. Variance moves from -2025 to -2026. Both series contain seven values.

[Decision tests](powerpoint-story-studio/tests/test_decision.py) · `python3 hub.py drill powerpoint-story-studio --check`

## [Python Architecture Engineer](python-architecture-engineer/SKILL.md)

Forbid imports from ui to pricing.rules in the sample. Find the shortest violating path and remove one edge in a copy.

**Expected evidence** · Show the chain through billing.totals. Verify the rule after the change and report any remaining strongly connected component.

[Decision tests](python-architecture-engineer/tests/test_decision.py) · `python3 hub.py drill python-architecture-engineer --check`

## [Rate Limit Engineer](rate-limit-engineer/SKILL.md)

Check whether a rejected A blocks B. Move the last arrival to 1000 ms.

**Expected evidence** · A's first rejection leaves a token for B. At 500 ms the global bucket still needs 500 ms. At 1000 ms A is admitted.

[Decision tests](rate-limit-engineer/tests/test_decision.py) · `python3 hub.py drill rate-limit-engineer --check`

## [Recurring Revenue Analyst](recurring-revenue-analyst/SKILL.md)

Reconcile the closing balance. Change the first new account to a prior payer and describe which values should change.

**Expected evidence** · Closing MRR is 6060.00, up 660.00. Opening customers close at 5160.00. Reclassification moves 700.00 from new to reactivation without affecting opening-customer retention.

[Decision tests](recurring-revenue-analyst/tests/test_decision.py) · `python3 hub.py drill recurring-revenue-analyst --check`

## [Redirect Map Engineer](redirect-map-engineer/SKILL.md)

Flatten the old path and introduce a reverse edge on the intermediate path after removing its terminal destination.

**Expected evidence** · A direct old path is within budget. The reverse edge creates a cycle and the missing entry remains a separate failure.

[Decision tests](redirect-map-engineer/tests/test_decision.py) · `python3 hub.py drill redirect-map-engineer --check`

## [Release Engineer](release-engineer/SKILL.md)

Use the sample manifest as baseline. Change the release notes and rename the CSS file without changing its bytes.

**Expected evidence** · Report a modified README, a removed old path and an added new path. Verify a repeated build produces identical ZIP bytes.

[Decision tests](release-engineer/tests/test_decision.py) · `python3 hub.py drill release-engineer --check`

## [Reliability Engineer](reliability-engineer/SKILL.md)

Calculate how many future good events the sample needs to return to its cumulative SLO. Confirm both sides of the boundary.

**Expected evidence** · Two bad events in five require 195 clean events at 99 percent. With 194 the objective still fails. Do not double-count the slow 503.

[Decision tests](reliability-engineer/tests/test_decision.py) · `python3 hub.py drill reliability-engineer --check`

## [Responsive Layout Engineer](responsive-layout-engineer/SKILL.md)

Move help to x=132 and shrink it to 28 pixels. Restore a 48 pixel width.

**Expected evidence** · The initial overlap is 480 square pixels and help exceeds the viewport. At x=132 a width of 28 is undersized. At width 48 the controls touch safely.

[Decision tests](responsive-layout-engineer/tests/test_decision.py) · `python3 hub.py drill responsive-layout-engineer --check`

## [Retrieval Evaluation Engineer](retrieval-evaluation-engineer/SKILL.md)

Explain the sample cancellation regression. Mark the displaced result's replacement explicitly irrelevant and rerun.

**Expected evidence** · The relevant b drops out of the cutoff. Candidate a moves from unjudged to judged zero with the same score. Preserve per-query evidence.

[Decision tests](retrieval-evaluation-engineer/tests/test_decision.py) · `python3 hub.py drill retrieval-evaluation-engineer --check`

## [Rooted Android Driver Engineer](rooted-android-driver-engineer/SKILL.md)

Summarize the existing gaming CSV with details and separate missing CPU readings from battery excursions.

**Expected evidence** · Show missing CPU sample 2 and battery temperature outside range at sample 3. Keep native units and avoid changing any device settings.

[Decision tests](rooted-android-driver-engineer/tests/test_decision.py) · `python3 hub.py drill rooted-android-driver-engineer --check`

## [SCD History Engineer](scd-history-engineer/SKILL.md)

Resolve the overlapping boundary and move the fact to the exact boundary.

**Expected evidence** · At time 9 both versions originally match. Moving b to 10 makes a fact at 10 match only b.

[Decision tests](scd-history-engineer/tests/test_decision.py) · `python3 hub.py drill scd-history-engineer --check`

## [Schema Drift Engineer](schema-drift-engineer/SKILL.md)

Restore string IDs and prices. Keep the extra currency field.

**Expected evidence** · The original mix introduces integer IDs, missing prices and nulls. Currency remains an addition after the risk flags clear.

[Decision tests](schema-drift-engineer/tests/test_decision.py) · `python3 hub.py drill schema-drift-engineer --check`

## [Senior Web Developer](senior-web-developer/SKILL.md)

Extend the sample form journey with a full-intersection assertion before the first click and editable and maxlength checks for the input.

**Expected evidence** · Verify all three viewport reports, the value after reload and the maxlength of 48. Demonstrate that an incorrect attribute expectation fails.

[Decision tests](senior-web-developer/tests/test_decision.py) · `python3 hub.py drill senior-web-developer --check`

## [SQLite Migration Engineer](sqlite-migration-engineer/SKILL.md)

Probe a duplicate primary key after the sample migration and then try a fresh key as a negative control for the rejection test.

**Expected evidence** · The duplicate must raise an integrity failure twice. The fresh key must fail the rejection expectation. Preserve the rollback digest.

[Decision tests](sqlite-migration-engineer/tests/test_decision.py) · `python3 hub.py drill sqlite-migration-engineer --check`

## [Streaming Tool Engineer](streaming-tool-engineer/SKILL.md)

Insert two different completion IDs across the bundled SSE events. Retry with one consistent ID.

**Expected evidence** · The mixed stream fails before export. The consistent stream assembles two calls in index order. Dispatch nothing.

[Decision tests](streaming-tool-engineer/tests/test_decision.py) · `python3 hub.py drill streaming-tool-engineer --check`

## [Subtitle Timing Engineer](subtitle-timing-engineer/SKILL.md)

Align the sample at 20 characters per second. Find any cue that needs more room and explain whether it can extend.

**Expected evidence** · The final cue is too fast. Quantify the deficit, distinguish the missing end boundary and verify the exported file by parsing it again.

[Decision tests](subtitle-timing-engineer/tests/test_decision.py) · `python3 hub.py drill subtitle-timing-engineer --check`

## [Telegram Delivery Engineer](telegram-delivery-engineer/SKILL.md)

Move the offset advance after both decisions. Remove the stale start and compare an unresolved send with one explicitly rejected before retry.

**Expected evidence** · The offset stays at 41 until the first turn finishes. A repeat before a rejection is ambiguous. A rejected send may be retried and confirmed once.

[Decision tests](telegram-delivery-engineer/tests/test_decision.py) · `python3 hub.py drill telegram-delivery-engineer --check`

## [Test Automation Engineer](test-automation-engineer/SKILL.md)

Run the constrained sample at strength three. Verify coverage with an independent enumeration and keep the pinned row first.

**Expected evidence** · Cover every feasible triple without Firefox on phone. Compare counts against the default pairwise run and report unused levels.

[Decision tests](test-automation-engineer/tests/test_decision.py) · `python3 hub.py drill test-automation-engineer --check`

## [Threshold Studio](threshold-studio/SKILL.md)

Review the example entrance shortcuts and add a direct route to the stop outside their graph in a temporary copy.

**Expected evidence** · Opening initially requires another navigation mode. Confirm a two-stop shortcut from threshold after editing and preserve the return path from terrace.

[Decision tests](threshold-studio/tests/test_decision.py) · `python3 hub.py drill threshold-studio --check`

## [Video Production Studio](video-production-studio/SKILL.md)

Place captions at frames 78 and 96 in the example plan. Pick a clean still from the middle shot.

**Expected evidence** · Only the first caption starts during the incoming fade. The middle solo range is [96,156) and the suggested frame is 125. Verify it in the render.

[Decision tests](video-production-studio/tests/test_decision.py) · `python3 hub.py drill video-production-studio --check`

## [Web and Android Reverse Engineering](web-android-reverse-engineering/SKILL.md)

Compare two sanitized local HARs with equal image counts but one missing image timing in the second.

**Expected evidence** · Show the count of timed and unknown image entries beside p95. Keep absent timings separate from zero and exclude URLs and headers from the report.

[Decision tests](web-android-reverse-engineering/tests/test_decision.py) · `python3 hub.py drill web-android-reverse-engineering --check`

## [Web Vitals Analyst](web-vitals-analyst/SKILL.md)

Check p75 before and after replacing 2500 with 4001. Do not fill absent interaction records.

**Expected evidence** · Initially LCP is good at 2500. The revised p75 is poor at 4001. INP remains insufficient.

[Decision tests](web-vitals-analyst/tests/test_decision.py) · `python3 hub.py drill web-vitals-analyst --check`

## [Webhook Delivery Auditor](webhook-delivery-auditor/SKILL.md)

Fill versions 5 and 6, then change the payload of the repeated b event.

**Expected evidence** · The contiguous watermark moves from 4 to 7. The changed payload forces a conflict instead of another duplicate.

[Decision tests](webhook-delivery-auditor/tests/test_decision.py) · `python3 hub.py drill webhook-delivery-auditor --check`

## [Word Report Studio](word-report-studio/SKILL.md)

Turn the example into a memo. Add a seventh period and verify the appendix transition.

**Expected evidence** · The original total row shows 4350, 6375 and -2025. The expanded document moves figures to a new page and repeats column headings.

[Decision tests](word-report-studio/tests/test_decision.py) · `python3 hub.py drill word-report-studio --check`

## [Word Template Engineer](word-template-engineer/SKILL.md)

Split a client token across bold and plain runs and repeat it in a header. Put the order token in a table.

**Expected evidence** · Three replacements use two fields. The client inherits the first run style and order 0007 keeps every zero. Missing data blocks publication.

[Decision tests](word-template-engineer/tests/test_decision.py) · `python3 hub.py drill word-template-engineer --check`
