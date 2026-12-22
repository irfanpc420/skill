# Backend and data

## Define the contract before wiring the client

For every operation identify the actor, resource, allowed changes, source of truth and failure semantics. Follow the project's conventions. For an HTTP API, record the method, path, accepted fields, response shape and caching rules. Validate types, ranges, lengths and unknown fields on the server. Reject invalid content before writes. Never accept a client-provided account ID, total or role as proof of authority.

| Situation | Typical HTTP behavior | Client response |
| --- | --- | --- |
| Created | 201, resource ID and canonical representation | Show the saved object |
| Invalid fields | 400 or 422 with stable field codes | Preserve input and show field guidance |
| Missing session | 401 | Request authentication |
| Forbidden | 403 or the product's disclosure-safe 404 | Remove unavailable actions and explain the next step |
| Stale version or unavailable capacity | 409 | Refresh affected state without discarding unrelated edits |
| Rate limited | 429 and retry guidance | Respect the delay |
| Server failure | 5xx and safe correlation ID | Reconcile an uncertain write before retrying |

Use stable, machine-readable error codes. Never return stack traces or raw database errors. Version public breaking changes deliberately.

## Protect the boundary

1. Reuse maintained framework auth, session and password libraries. Verify identity server-side. For cookie sessions use HTTPS, Secure, HttpOnly, appropriate SameSite behavior and CSRF protection for state-changing operations. Rotate sessions at sign-in and privilege changes.
2. Authorize each operation and each object. Scope queries by the authenticated tenant or owner. Restrict returned and writable fields separately. Include negative tests with separate synthetic accounts and roles.
3. Parameterize queries. Allowlist sortable columns. Use contextual escaping, safe templating and a maintained sanitizer for supported rich text. Restrict cross-origin access to required origins. Keep provider tokens in server-only configuration.
4. Bound request sizes, pagination and timeouts. Validate uploads by actual content and size, isolate storage and authorize downloads. For external fetches, allow only required destinations and validate redirects. Avoid logging payloads, cookies and sensitive query strings.

## Make persistence reliable

- Model invariants as unique, foreign-key and check constraints where possible. Use explicit transactions for changes that must succeed together. Handle conflicting writes through conditional updates, version checks or row locks. Keep external network calls outside the transaction.
- Use integer minor units with a currency code or an appropriate decimal type for money. Store instants with explicit timezone semantics. Preserve the local timezone and recurrence rule for scheduled events.
- Select the required columns. Measure query count and inspect representative plans before indexing. Match indexes to filters and ordering. Bound result sizes and use stable pagination with a unique tie breaker. Avoid a database query per list item.
- For retried writes, scope the idempotency key to the actor and operation, bind it to the normalized input, and store the result atomically. An identical retry returns the original result. Conflicting input with the same key must fail clearly.
- For jobs, persist an outbox record with the business change. Make consumers safe to retry, limit attempts and surface exhausted jobs for review. Verify provider webhook signatures with the official SDK and original body. Deduplicate event IDs and handle out-of-order delivery. Confirm payment status on the server.

## Evolve safely

For a live schema, add compatible fields, deploy code that handles both versions, backfill in resumable batches and verify counts before tightening constraints. Remove old fields only after old readers and rollback versions have retired. Test migrations on disposable representative data. Document which rollback steps restore code and which require data recovery.

Cache public responses with an explicit freshness policy. Include all relevant variants in cache keys. Keep personalized results out of shared caches. Invalidate affected entries after commit. Track latency, error rates and slow queries using request IDs without collecting unnecessary personal data.

Further reading includes [MDN HTTP](https://developer.mozilla.org/en-US/docs/Web/HTTP) and the [OWASP Cheat Sheet Series](https://cheatsheetseries.owasp.org/).
