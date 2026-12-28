# Product analytics

[Event log](event-log-auditor/SKILL.md) · [Conversion](conversion-funnel-engineer/SKILL.md) · [Retention](cohort-retention-analyst/SKILL.md) · [Experiment](ab-test-analyst/SKILL.md) · [Subscriber revenue](recurring-revenue-analyst/SKILL.md)

Open the [sample dashboard](assets/product-review.html) from a downloaded checkout in a local browser. Switch conversion rates to counts, expand step losses and scroll the return matrix. The report contains aggregate values and embedded styles. It makes no network requests and needs no JavaScript.

## First run

Use Python 3.10+ in a trusted checkout. On Windows use `py -3`. No database or external Python packages are needed for the five skills or the dashboard.

```sh
python3 analytics.py --out ../sample-review
python3 hub.py drill --pack analytics --check
python3 hub.py install --pack analytics --to ~/.agents/skills
```

Open `../sample-review/index.html` and check `../sample-review/report.json`. Keep the checkout for the combined dashboard. Each installed skill also runs independently. Use a new directory for every output.

### Explain these results before adapting the inputs

| Question | Evidence from the fictional data |
| --- | --- |
| Why are there 466 accepted events from 469 rows? | Two matching retries and one event at the exclusive cutoff |
| Where do users leave? | In 48 hours 120 → 96 → 64 → 44. The largest absolute loss is 32 before activation. One visitor is still pending |
| Does a shorter window change the answer? | In one hour 121 → 96 → 64 → 7. Publication is now the largest loss. Time to completion matters |
| Is day 14 retention zero? | No cohort has completed day 14. Day 7 is observable for 56 people, of whom 19 returned |
| Is the experiment actionable? | 60/200 vs 90/200, +15 percentage points. The 95% interval of +5.51 to +24.11 clears a 3-point threshold. Randomization and operational guardrails still need review |
| How can revenue grow while customers spend less? | Opening customers fell from 5,400 to 5,160. New and returning payers added 900, leaving 6,060 at close |

## Use your own exports

```sh
python3 analytics.py --init ../private-exports
```

Replace all three sample CSVs and edit `settings.json` in that folder. The combined report treats the experiment and subscription accounts as separate populations from the event log. Never infer a causal link across the three sources. If you only have one export, use the corresponding standalone tool. Keep fictional records out of production reports.

| Input | Settings and checks |
| --- | --- |
| [events.csv](event-log-auditor/examples/events.csv) | Update the events, funnel and retention sections. Supply the same exclusive cutoff, event vocabulary and matching labels. Include enough first-entry history |
| [experiment.csv](ab-test-analyst/examples/experiment.csv) | One completed binary outcome per assigned unit. Supply the original planned total, allocation and practical threshold |
| [mrr.csv](recurring-revenue-analyst/examples/mrr.csv) | Two aligned account snapshots with prior payer history, one currency and independent opening, closing and account controls |

```sh
python3 analytics.py --inputs ../private-exports --out ../review-v1
```

For a single analysis copy its own `examples/case.json` and adapt it. The combined settings file has five sections, while the individual tool expects just its section.

```sh
python3 hub.py run event-log-auditor ../event-settings.json --csv ../private-exports/events.csv
```

**If publication stops** · Check the event audit for ties, unknown or missing labels and feed gaps. Compare the three cutoffs and verify account controls separately. Investigate source errors before adjusting rules. A failed experiment eligibility check leaves other panels available and withholds the comparative interval. A duplicate assignment fails validation entirely.

**Limits** · These tools load files into memory. Use pseudonymous identifiers and trusted local directories. Keep names, addresses and secrets out of labels. Small cells can identify individuals even in aggregates. Check coverage, extraction dates and source lineage independently. Keep a private copy of the input settings with the run. Regenerate after any data change.

## Challenge the agent

Give the agent the following task without the example table. Use a disposable export with changed identifiers and a different cutoff.

> Use the analytics pack to decide which onboarding step needs investigation. Reconcile event counts first. Compare one-hour and 48-hour windows on a common eligible population as well as their original populations. Explain any ranking change. Show the retention denominators, challenge the experiment threshold and reconcile subscription growth to existing payers. Return the dashboard, raw aggregate results, reproducible commands and the evidence that could change your recommendation.

For a common population, filter both histories to the same users whose first entry is at least 48 hours before the cutoff. Preserve all their events. Score the agent on reconciled counts, valid comparisons, explicit uncertainty, verified artifacts and independent checks. A passing software test suite alone cannot establish agent quality.
