# Worked example · Reserve the last seat

**Brief** — A signed-in attendee can reserve one seat per workshop. The final seat can be claimed by only one attendee. Refreshing the page or retrying after a timeout must not create a second booking.

## Design the interaction

Show the date, local time with timezone, venue and availability beside the action. Use a real form so keyboard users can submit. On submit, show “Reserving…” and keep the button from submitting twice. Announce confirmation or a sold-out result in a status region. If a request times out, show “Checking your reservation…” and look up the attendee's status before offering another attempt.

## Agree on the API

- `GET /api/workshops/w1` returns the public workshop details and a current availability estimate.
- `POST /api/workshops/w1/reservations` uses the authenticated account and an `Idempotency-Key` generated once per submission. The server derives the quantity of one. A successful response returns 201 with the reservation ID.
- `GET /api/me/reservations?workshop=w1` returns only the current attendee's records. Disable shared caching for this response.
- A full workshop returns 409 with `sold_out`. A repeat booking with a different key can return the existing reservation. Reusing one key for a different workshop returns a conflict.

## Implement the invariant

For a relational database with transactions, enforce `remaining >= 0` on workshops and a unique pair `(workshop_id, account_id)` on reservations. Store request outcomes with a unique key on `(account_id, operation, idempotency_key)`. Scope workshop queries to the permitted tenant. Use one consistent lock order.

1. Authenticate and authorize. Start a transaction. Claim the request key using the database's atomic insert-on-conflict facility. On a duplicate, compare the request fingerprint and return the committed result or a key conflict. A concurrent duplicate must wait for completion or receive a retriable in-progress status.
2. Lock the authorized workshop row using `SELECT … FOR UPDATE` on PostgreSQL. Check for an existing reservation **before** testing remaining capacity. A returning attendee can have the final seat.
3. Execute the conditional update below with bound parameters. If no row returns, record the sold-out response for this key and commit without inserting a reservation.
4. Insert the reservation, store the success response and add a notification outbox entry in the same transaction. Commit, then return the recorded result. Roll back the whole transaction on an unexpected error. A worker handles delivery after commit.

```sql
UPDATE workshops
SET remaining = remaining - 1
WHERE id = $1 AND tenant_id = $2 AND remaining > 0
RETURNING remaining;
```

This example assumes one authoritative database and no cancellation workflow. If cancellations are required, define seat release, historical records and the uniqueness rule for active reservations together.

## Verify the whole path

| Test | Observable result |
| --- | --- |
| Two accounts, separate connections, simultaneous requests for one seat | One reservation, one sold-out result, zero remaining, one notification job |
| Same key replayed after a lost response | Same ID and stored response, no additional job |
| Same attendee submits with a new key | Original booking remains visible, capacity unchanged |
| Failure after the decrement and before insert | No partial reservation or decrement survives rollback |
| Another account loads its own reservations | No other attendee's record appears |
| Keyboard booking followed by refresh | Status is announced and the confirmed booking survives reload |

Use the actual database engine for concurrency tests. A sequential mock cannot establish that the row lock and unique constraints work together.
