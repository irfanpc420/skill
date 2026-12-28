# Skill Hub field exercises

Use these tasks to evaluate an agent on local examples. Follow the skill link for the expected evidence. Give the agent a fresh copy of the inputs, keep the originals unchanged and ask for a reproducible result. For a stronger evaluation, change one input and confirm the answer changes for the right reason.

Run `python3 hub.py drill --pack agents --json` for prompts or add `--answers` for review criteria. The optional `--check` runs packaged regression tests. Assess the agent’s work separately.

## [A/B Test Analyst](ab-test-analyst/SKILL.md#local-exercise)

**Challenge a positive result** · Compare the result against thresholds of 3 and 10 percentage points as a sensitivity exercise. Then change only the planned treatment share to 0.70.

[Source tests](ab-test-analyst/tests/test_decision.py) · `python3 hub.py drill ab-test-analyst --check`

## [Accessibility Engineer](accessibility-engineer/SKILL.md#local-exercise)

**Audit composite widgets** · Give a listbox id x, aria-owns "x x" and aria-activedescendant "a b". Reproduce and repair the references.

[Source tests](accessibility-engineer/tests/test_decision.py) · `python3 hub.py drill accessibility-engineer --check`

## [Agent Recovery Engineer](agent-recovery-engineer/SKILL.md#local-exercise)

**Choose a resume policy** · Compare the three bundled retry policies when the receiver committed before the reply was lost.

[Source tests](agent-recovery-engineer/tests/test_decision.py) · `python3 hub.py drill agent-recovery-engineer --check`

## [Agent Tool Engineer](agent-tool-engineer/SKILL.md#local-exercise)

**Trace a schema mismatch** · Close the lookup argument object to additional fields, then insert an extra key in just the second call. Keep both replies.

[Source tests](agent-tool-engineer/tests/test_decision.py) · `python3 hub.py drill agent-tool-engineer --check`

## [AI Evaluation Engineer](ai-evaluation-engineer/SKILL.md#local-exercise)

**Gate paired changes** · Explain why the sample benchmark should block a release despite its mean improvement. Repeat with both candidate scores and baseline scores identical and no critical tasks.

[Source tests](ai-evaluation-engineer/tests/test_decision.py) · `python3 hub.py drill ai-evaluation-engineer --check`

## [Android 3D Game Developer](android-3d-game-developer/SKILL.md#local-exercise)

**Measure the worst one percent** · Replay the bundled CSV at 60 FPS and replace only the 80 ms stall with 16 ms. Compare the tail and identify what still misses budget.

[Source tests](android-3d-game-developer/tests/test_decision.py) · `python3 hub.py drill android-3d-game-developer --check`

## [Android Compose Developer](android-compose-developer/SKILL.md#local-exercise)

**Find recovery paths in a reducer** · Set Ready as the reducer goal. Remove the Retry transition and replay a fresh trace without the Retry event.

[Source tests](android-compose-developer/tests/test_decision.py) · `python3 hub.py drill android-compose-developer --check`

## [Android Frame Engineer](android-frame-engineer/SKILL.md#local-exercise)

**Separate recorded deadlines from estimates** · Replay the same sample dump with and without the FrameDeadline column name at 60 Hz.

[Source tests](android-frame-engineer/tests/test_decision.py) · `python3 hub.py drill android-frame-engineer --check`

## [Android Localization Engineer](android-localization-engineer/SKILL.md#local-exercise)

**Audit locale-specific plural coverage** · Require the few quantity in the example resource review and preserve the supplied receipt formatting bug.

[Source tests](android-localization-engineer/tests/test_decision.py) · `python3 hub.py drill android-localization-engineer --check`

## [Android Root Guide](android-root-guide/SKILL.md#local-exercise)

**Reconcile verified boot evidence** · Add a yellow verified boot observation to the supplied locked ADB sample. Compare it against Fastboot offline.

[Source tests](android-root-guide/tests/test_decision.py) · `python3 hub.py drill android-root-guide --check`

## [Android Startup Engineer](android-startup-engineer/SKILL.md#local-exercise)

**Catch a slow tail** · Set median and p90 increase caps to 50 and 39 ms respectively in the startup benchmark.

[Source tests](android-startup-engineer/tests/test_decision.py) · `python3 hub.py drill android-startup-engineer --check`

## [API Contract Engineer](api-contract-engineer/SKILL.md#local-exercise)

**Check output guarantees** · In the sample 201 response add an inline JSON object that requires id only before the change. Keep the existing input change.

[Source tests](api-contract-engineer/tests/test_decision.py) · `python3 hub.py drill api-contract-engineer --check`

## [Browser Interaction Engineer](browser-interaction-engineer/SKILL.md#local-exercise)

**Catch form drift before a click** · Use the local draft editor. Fill a second field that silently resets Title just before Save. Enable guard_fills.

[Source tests](browser-interaction-engineer/tests/test_decision.py) · `python3 hub.py drill browser-interaction-engineer --check`

## [Canary Release Engineer](canary-release-engineer/SKILL.md#local-exercise)

**Explain a held rollout** · Introduce a one-unit telemetry gap before the last window. Compare the recommendation against the contiguous example.

[Source tests](canary-release-engineer/tests/test_decision.py) · `python3 hub.py drill canary-release-engineer --check`

## [CI Pipeline Engineer](ci-pipeline-engineer/SKILL.md#local-exercise)

**Find competing critical paths** · Extend unit to 80 seconds. Explain why optimizing just browser may leave the unrestricted schedule unchanged.

[Source tests](ci-pipeline-engineer/tests/test_decision.py) · `python3 hub.py drill ci-pipeline-engineer --check`

## [CLI Tool Developer](cli-tool-developer/SKILL.md#local-exercise)

**Project sparse records** · Default amount to zero for paid records. Supply one missing amount, one explicit null and an unpaid record.

[Source tests](cli-tool-developer/tests/test_decision.py) · `python3 hub.py drill cli-tool-developer --check`

## [Cohort Retention Analyst](cohort-retention-analyst/SKILL.md#local-exercise)

**Audit the denominator** · Reconcile day 7 and day 14. Add a second edit for one existing returning user on the same day under a new event ID.

[Source tests](cohort-retention-analyst/tests/test_decision.py) · `python3 hub.py drill cohort-retention-analyst --check`

## [Conversion Funnel Engineer](conversion-funnel-engineer/SKILL.md#local-exercise)

**Find the bottleneck** · Identify the largest absolute stage loss. Shorten the window from 48 hours to one hour. Reconcile the new eligible population and completions.

[Source tests](conversion-funnel-engineer/tests/test_decision.py) · `python3 hub.py drill conversion-funnel-engineer --check`

## [Data Pipeline Engineer](data-pipeline-engineer/SKILL.md#local-exercise)

**Reconcile accepted amounts** · Reconcile the example sales CSV and explain why summing every numeric-looking cell would overstate the load.

[Source tests](data-pipeline-engineer/tests/test_decision.py) · `python3 hub.py drill data-pipeline-engineer --check`

## [Dependency Review Engineer](dependency-review-engineer/SKILL.md#local-exercise)

**Review unchanged versions** · Compare two local npm v3 package entries with the same version and a removed integrity value.

[Source tests](dependency-review-engineer/tests/test_decision.py) · `python3 hub.py drill dependency-review-engineer --check`

## [Design System Engineer](design-system-engineer/SKILL.md#local-exercise)

**Compare theme overrides** · Override paper with #101112 for a night theme. Find a formerly readable foreground and repair its alias without altering the day theme.

[Source tests](design-system-engineer/tests/test_decision.py) · `python3 hub.py drill design-system-engineer --check`

## [Event Log Auditor](event-log-auditor/SKILL.md#local-exercise)

**Audit a stalled feed** · Move the cutoff to April 25 at midnight UTC. Determine which validation rule changes and explain how you would investigate it.

[Source tests](event-log-auditor/tests/test_decision.py) · `python3 hub.py drill event-log-auditor --check`

## [Excel Formula Auditor](excel-formula-auditor/SKILL.md#local-exercise)

Find a constant and a divergent calculation in the sales column. Repair a copy using the approved first formula.

[Source tests](excel-formula-auditor/tests/test_decision.py) · `python3 hub.py drill excel-formula-auditor --check`

## [Excel Model Studio](excel-model-studio/SKILL.md#local-exercise)

Build a model with a fixed plan and three volume scenarios. Switch Base to High and explain which totals move.

[Source tests](excel-model-studio/tests/test_decision.py) · `python3 hub.py drill excel-model-studio --check`

## [Excel Reconciliation Engineer](excel-reconciliation-engineer/SKILL.md#local-exercise)

Match the two example ledgers within one cent, then set tolerance to zero and compare exceptions.

[Source tests](excel-reconciliation-engineer/tests/test_decision.py) · `python3 hub.py drill excel-reconciliation-engineer --check`

## [Frontend Performance Engineer](frontend-performance-engineer/SKILL.md#local-exercise)

**Detect request fan-out** · Cap the example at three requests overall and zero images. Keep the unknown image body size.

[Source tests](frontend-performance-engineer/tests/test_decision.py) · `python3 hub.py drill frontend-performance-engineer --check`

## [glTF Performance Engineer](gltf-performance-engineer/SKILL.md#local-exercise)

**Select a mesh for LOD work** · Compare both example scenes. Identify the mesh that should get the first LOD experiment and explain repeated use.

[Source tests](gltf-performance-engineer/tests/test_decision.py) · `python3 hub.py drill gltf-performance-engineer --check`

## [Job Queue Engineer](job-queue-engineer/SKILL.md#local-exercise)

**Replay scheduler wakeups** · Keep only enqueue and first claim in the example, renew generation one at time four and inspect snapshots at five and nine.

[Source tests](job-queue-engineer/tests/test_decision.py) · `python3 hub.py drill job-queue-engineer --check`

## [LLM Cache Engineer](llm-cache-engineer/SKILL.md#local-exercise)

**Bound missing cache telemetry** · Estimate total prompt reuse in the bundled OpenRouter example while preserving missing telemetry.

[Source tests](llm-cache-engineer/tests/test_decision.py) · `python3 hub.py drill llm-cache-engineer --check`

## [MCP Server Developer](mcp-server-developer/SKILL.md#local-exercise)

**Check structured tool consumers** · Discover the text tool, call it with Café and then send 10001 characters over local stdio.

[Source tests](mcp-server-developer/tests/test_decision.py) · `python3 hub.py drill mcp-server-developer --check`

## [Observability Engineer](observability-engineer/SKILL.md#local-exercise)

**Distinguish concurrency from wall time** · Slide the example cache span start from 45 to 75 ms while keeping the end fixed.

[Source tests](observability-engineer/tests/test_decision.py) · `python3 hub.py drill observability-engineer --check`

## [Offline Sync Engineer](offline-sync-engineer/SKILL.md#local-exercise)

**Apply reviewed conflict decisions** · Resolve the sample title in favor of local. Repeat after remote has independently returned to Draft using the same resolution.

[Source tests](offline-sync-engineer/tests/test_decision.py) · `python3 hub.py drill offline-sync-engineer --check`

## [Offline Web Engineer](offline-web-engineer/SKILL.md#local-exercise)

**Plan a service worker update** · Use the first public snapshot hashes as the baseline. Rebuild unchanged and then change only the stylesheet in a temporary copy.

[Source tests](offline-web-engineer/tests/test_decision.py) · `python3 hub.py drill offline-web-engineer --check`

## [PostgreSQL Query Engineer](postgres-query-engineer/SKILL.md#local-exercise)

**Separate repeated work and buffer activity** · Add 90 shared hit blocks and 10 reads to the sample Bitmap Heap Scan. Explain the total rows and hit ratio.

[Source tests](postgres-query-engineer/tests/test_decision.py) · `python3 hub.py drill postgres-query-engineer --check`

## [Power Query Engineer](power-query-engineer/SKILL.md#local-exercise)

Combine the two differently ordered CSV files. Duplicate the north invoice in the south file in a temporary copy.

[Source tests](power-query-engineer/tests/test_decision.py) · `python3 hub.py drill power-query-engineer --check`

## [PowerPoint Layout Auditor](powerpoint-layout-auditor/SKILL.md#local-exercise)

Repair the sample boxes and keep the smallest type at or above 12 points.

[Source tests](powerpoint-layout-auditor/tests/test_decision.py) · `python3 hub.py drill powerpoint-layout-auditor --check`

## [PowerPoint Story Studio](powerpoint-story-studio/SKILL.md#local-exercise)

Build the sample review. Add a seventh period with forecast 5 and plan 6, then inspect the native chart and notes.

[Source tests](powerpoint-story-studio/tests/test_decision.py) · `python3 hub.py drill powerpoint-story-studio --check`

## [Python Architecture Engineer](python-architecture-engineer/SKILL.md#local-exercise)

**Enforce module boundaries** · Forbid imports from ui to pricing.rules in the sample. Find the shortest violating path and remove one edge in a copy.

[Source tests](python-architecture-engineer/tests/test_decision.py) · `python3 hub.py drill python-architecture-engineer --check`

## [Recurring Revenue Analyst](recurring-revenue-analyst/SKILL.md#local-exercise)

**Explain growth despite churn** · Reconcile the closing balance. Change the first new account to a prior payer and describe which values should change.

[Source tests](recurring-revenue-analyst/tests/test_decision.py) · `python3 hub.py drill recurring-revenue-analyst --check`

## [Release Engineer](release-engineer/SKILL.md#local-exercise)

**Review archive drift** · Use the sample manifest as baseline. Change the release notes and rename the CSS file without changing its bytes.

[Source tests](release-engineer/tests/test_decision.py) · `python3 hub.py drill release-engineer --check`

## [Reliability Engineer](reliability-engineer/SKILL.md#local-exercise)

**Estimate recovery volume** · Calculate how many future good events the sample needs to return to its cumulative SLO. Confirm both sides of the boundary.

[Source tests](reliability-engineer/tests/test_decision.py) · `python3 hub.py drill reliability-engineer --check`

## [Retrieval Evaluation Engineer](retrieval-evaluation-engineer/SKILL.md#local-exercise)

**Inspect displaced results** · Explain the sample cancellation regression. Mark the displaced result's replacement explicitly irrelevant and rerun.

[Source tests](retrieval-evaluation-engineer/tests/test_decision.py) · `python3 hub.py drill retrieval-evaluation-engineer --check`

## [Rooted Android Driver Engineer](rooted-android-driver-engineer/SKILL.md#local-exercise)

**Separate sensor loss from threshold excursions** · Summarize the existing gaming CSV with details and separate missing CPU readings from battery excursions.

[Source tests](rooted-android-driver-engineer/tests/test_decision.py) · `python3 hub.py drill rooted-android-driver-engineer --check`

## [Senior Web Developer](senior-web-developer/SKILL.md#local-exercise)

**Verify interactive state at each breakpoint** · Extend the sample form journey with a full-intersection assertion before the first click and editable and maxlength checks for the input.

[Source tests](senior-web-developer/tests/test_decision.py) · `python3 hub.py drill senior-web-developer --check`

## [SQLite Migration Engineer](sqlite-migration-engineer/SKILL.md#local-exercise)

**Prove invalid writes fail** · Probe a duplicate primary key after the sample migration and then try a fresh key as a negative control for the rejection test.

[Source tests](sqlite-migration-engineer/tests/test_decision.py) · `python3 hub.py drill sqlite-migration-engineer --check`

## [Streaming Tool Engineer](streaming-tool-engineer/SKILL.md#local-exercise)

**Detect replayed provider fragments** · Insert two different completion IDs across the bundled SSE events. Retry with one consistent ID.

[Source tests](streaming-tool-engineer/tests/test_decision.py) · `python3 hub.py drill streaming-tool-engineer --check`

## [Subtitle Timing Engineer](subtitle-timing-engineer/SKILL.md#local-exercise)

**Estimate caption room** · Align the sample at 20 characters per second. Find any cue that needs more room and explain whether it can extend.

[Source tests](subtitle-timing-engineer/tests/test_decision.py) · `python3 hub.py drill subtitle-timing-engineer --check`

## [Test Automation Engineer](test-automation-engineer/SKILL.md#local-exercise)

**Cover three-way regressions** · Run the constrained sample at strength three. Verify coverage with an independent enumeration and keep the pinned row first.

[Source tests](test-automation-engineer/tests/test_decision.py) · `python3 hub.py drill test-automation-engineer --check`

## [Threshold Studio](threshold-studio/SKILL.md#local-exercise)

**Rehearse alternate tour routes** · Review the example entrance shortcuts and add a direct route to the stop outside their graph in a temporary copy.

[Source tests](threshold-studio/tests/test_decision.py) · `python3 hub.py drill threshold-studio --check`

## [Video Production Studio](video-production-studio/SKILL.md#local-exercise)

**Pick clean stills and check caption entrances** · Place captions at frames 78 and 96 in the example plan. Pick a clean still from the middle shot.

[Source tests](video-production-studio/tests/test_decision.py) · `python3 hub.py drill video-production-studio --check`

## [Web & Android Reverse Engineering](web-android-reverse-engineering/SKILL.md#local-exercise)

**Compare release timing by media type** · Compare two sanitized local HARs with equal image counts but one missing image timing in the second.

[Source tests](web-android-reverse-engineering/tests/test_decision.py) · `python3 hub.py drill web-android-reverse-engineering --check`

## [Word Report Studio](word-report-studio/SKILL.md#local-exercise)

Turn the example into a memo. Add a seventh period and verify the appendix transition.

[Source tests](word-report-studio/tests/test_decision.py) · `python3 hub.py drill word-report-studio --check`

## [Word Template Engineer](word-template-engineer/SKILL.md#local-exercise)

Split a client token across bold and plain runs and repeat it in a header. Put the order token in a table.

[Source tests](word-template-engineer/tests/test_decision.py) · `python3 hub.py drill word-template-engineer --check`
