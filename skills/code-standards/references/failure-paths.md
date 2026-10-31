# Failure paths

> Examples are TypeScript and Python. The principles are language-agnostic. Plan-time review of
> the same ground is the resilience and observability review in `/codebase-eng-review`, with
> `codebase-eng-review/references/resilience-review.md` and
> `codebase-eng-review/references/observability-review.md`. Load those for the full checklists.

Apply this when the code makes an outbound call, consumes a queue, handles a webhook, runs on a
schedule, retries, or accepts a mutation that a client can submit twice. Code that does none of
these needs only the error and logging sections.

## Set a timeout on every outbound call

Most clients default to no timeout. A hung call holds a worker and a connection until the process
restarts, and it looks like an outage. Set the timeout in the code, and set connect and read
separately where the library allows it.

```python
requests.get(url)                  # ❌ waits forever
requests.get(url, timeout=(2, 5))  # ✅ connect 2 s, read 5 s
```

- Set `statement_timeout` on the database session too. A client timeout abandons the request, and
  the database keeps working.
- Downstream timeouts multiplied by attempts must fit inside the inbound request's budget.
  Otherwise the caller gives up while your handler keeps working.

## Retry only what is safe, and bound it

- Retry idempotent operations, or operations that carry an idempotency key. Nothing else.
- Back off exponentially with full jitter. A fixed `sleep(1)` synchronises every client against a
  recovering dependency.
- Bound the retry by attempt count and by total elapsed time.
- Retry timeouts, connection resets, 429 and 5xx. Never retry other 4xx, validation errors, or
  auth errors. A deterministic failure only multiplies load.
- Honour `Retry-After` when the response sends it.
- Retry at one layer. Three layers that each retry three times send up to 27 calls to the bottom
  one.

## Make every mutation safe to run twice

Client retries, queue redelivery, webhooks, cron overlap, and pod restarts all run code more than
once. Assignment is idempotent (`status = 'paid'`). Accumulation is not (`balance += x`, an
`INSERT` with no constraint, a sent email).

- A non-idempotent path needs an idempotency key from the client or from the upstream event ID. A
  timestamp, or a UUID generated inside the handler, is not a key.
- Check the key in the same atomic step as the write: a unique constraint or a conditional
  update. A read followed by an insert leaves a window for a second caller.
- Enforce check-then-act in the datastore, not in two application statements.

```python
# ❌ two callers both pass the check
if not await exists(order_id):
    await create(order_id)

# ✅ the constraint decides
await db.execute("INSERT INTO orders (id, ...) VALUES ($1, ...) ON CONFLICT (id) DO NOTHING", order_id)
```

## Know what a half-finished operation leaves behind

For each multi-step operation, name what remains when step *k* of *n* fails. If the answer is
"a charged customer and no shipment", add a compensating action or a reconciliation job.

- Do not hold a database transaction open across an HTTP call.
- A database write followed by an event publish is a dual write, and the two will diverge. Use a
  transactional outbox.

## Carry the cause and the context in every error

- Rethrow with the cause: `raise NotFoundError(...) from e`, `new Error(msg, { cause: err })`.
- Name the operation and the identifier: "failed to charge order 8841", not "failed".
- Do not catch broadly and continue. Never write `except Exception: pass`.
- Log where the error is handled, not at every layer that rethrows it.
- Do not return stack traces or SQL to the caller.

## Log for the reader at 03:00

The reader has logs, metrics, and traces, and no debugger.

- Use structured fields, not values interpolated into the message. A string cannot be filtered by
  tenant.
- Keep the level honest. `error` means someone should look. A retryable blip is `warning`.
- Log identifiers, not payloads. Never log secrets or personal data.
- Carry the correlation ID across async boundaries: background tasks, queue message headers, and
  scheduled jobs that an earlier request triggered.
- Never label a metric with an unbounded value such as a user ID, a request ID, or a raw URL path.
- Emit the failure signal when you write the code path. A path that fails silently can stay broken
  for weeks.
