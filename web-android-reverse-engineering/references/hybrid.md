# WebView and cross-client reconstruction

## Build one timeline

A hybrid flow can cross a web component, a native host, a background worker and a server. Use an owned instrumented debug build and sanitized local test adapter. Give each synthetic user action an opaque test ID. Record elapsed time within each process. Wall-clock ordering across devices is uncertain unless synchronized. Use matching action IDs and acknowledgements to establish causality.

| Sequence | Producer | Event | Evidence |
| --- | --- | --- | --- |
| 1 | Web UI | Submit selected draft revision 7 | Local event log |
| 2 | Native host | Accepted revision 7 for queueing | Debug callback |
| 3 | Local store | Transaction completed | Test database assertion |
| 4 | Worker | Sent revision 7 after connectivity returned | Fake transport receipt |
| 5 | Test server | Committed once | Synthetic record count |
| 6 | Web UI | Displayed confirmed revision | Render assertion after reload |

A callback at step 2 cannot justify showing “Synced”. Distinguish “Saving”, “Saved on device”, “Sync pending”, “Synced” and “Needs attention”. For each transition define the authoritative component, durable evidence and behavior after a crash.

## Separate competing causes

| Experiment | Hold constant | Change | Interpretation |
| --- | --- | --- | --- |
| Web-only | Content and fake response | Browser vs embedded WebView | A shared defect points toward web state or rendering |
| Host-only | Serialized fixture and schema | Native adapter with a fake UI | A mismatch before the worker narrows the issue to the host |
| Lifecycle | Action ID and payload | Recreate screen between accept and commit | A loss suggests premature acknowledgement or cancellation |
| Duplicate delivery | Same key and revision | Deliver twice in the local harness | One committed record verifies the deduplication invariant |
| Schema evolution | Client action | Old vs new fixture fields | Missing, null and empty values may travel differently |

For a contract mismatch, compare the serializer and consumer in both clients. Record field name, data type, unit, timezone, nullability, enum fallback, compatibility version and unknown-field handling. Use fixture values at boundaries, including zero quantities and dates that cross midnight. Build a minimal test vector that both implementations can run without a live service.

## Worked failure

A form reports success immediately after the host callback. A forced activity recreation at that moment loses the draft. One theory is a WebView reload. Another is cancellation before the local database commit. In the local harness, hold the commit behind a controllable barrier, recreate the screen, then release it. Compare the durable row with the UI. A committed row with a blank screen points to restoration. No row and a cancelled task point to write ownership. An absent callback points earlier in the event sequence.

If source maintenance is in scope, acknowledge local persistence only after commit, keep queued work independent of the view and reconcile the latest confirmed revision on recreation. Test duplicate delivery, cancellation, offline restart and a late acknowledgement from an older revision.
