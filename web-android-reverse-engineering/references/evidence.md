# Evidence, confidence and handoff

## Preserve a reproducible case

Use a private working directory with separate originals, sanitized inputs, generated reports and notes. Keep it outside the public skill hub. Record provenance, release label, collection time with timezone, SHA-256, operating system, interpreter version and tool revision. A file hash anchors a comparison. It cannot establish the identity of its publisher.

Make a copy before sanitizing. Remove credentials, personal content, session information and account identifiers. If removal changes the relevant data, substitute synthetic values of the same type and length and document the effect. Treat report output as private until reviewed. Keep only necessary evidence and follow the owner's retention policy.

## Rank competing explanations

- **Observed** means directly present in a named artifact or reproducible run. Include the position, field or event ID.
- **Inferred** means observations are consistent with an explanation. State a competing explanation and an experiment that can distinguish it.
- **Unresolved** means a required artifact, mapping, comparison or runtime check is missing. State the minimum additional evidence.

For a new regression, align the release pair first. Check build flags, dependencies, data snapshot, OS, locale and cache. If the first failing build is uncertain, use the owner's local build archive and a deterministic pass/fail test to narrow the interval. A midpoint search needs a stable monotonic failure. If the issue is intermittent, repeat runs and report counts instead of declaring a precise introducing revision.

## Worked conclusion

“Build B includes 19,400 more known response-body bytes in the supplied fixture. A new JSON response and a larger script account for the difference. These captures contain two and three entries. They do not identify when the page became interactive. Repeat the same navigation with fixed cache state and compare the render trace before prioritizing a code change.”

See the [report template](../templates/report.md) for a reusable handoff. Include only fields relevant to the question.
