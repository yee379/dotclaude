# Correctness

> Examples are Python and SQL. The principles are language-agnostic. Plan-time review of the same
> ground is the correctness review in `/codebase-eng-review` with `codebase-eng-review/references/correctness-classics.md`.
> Load that for the full checklist.

These defects produce no error. They produce wrong answers, and production finds them. Apply the
section that matches what the code touches.

## Time

- Use timezone-aware datetimes. `datetime.now()` and `datetime.utcnow()` are both naive. Write
  `datetime.now(UTC)`.
- Store UTC and render local. Use `timestamptz` columns, not `timestamp`. A `timestamp` column
  drops the offset, and nothing recovers it later.
- Measure durations with a monotonic clock (`time.monotonic()`). A wall-clock correction can make
  an elapsed time negative.
- Schedule recurring jobs in UTC. A job at 02:30 local time runs twice on one day a year and not
  at all on another.
- State whose midnight "today" means for daily totals and expiry.
- Never use a truncated timestamp as an equality key or a cursor. Python keeps microseconds,
  JavaScript keeps milliseconds, and some columns keep seconds.
- Give expiry checks a clock-skew tolerance when two services compare timestamps.

## Numbers and money

- Never use a float for money. Use `Decimal` or integer minor units, and a `numeric` column.
- State the rounding mode, and use the same mode in the code and in the database.
- Pick a column type that bounds the real range. `int4` ends at 2.1 billion.
- Guard every division, and every average over a possibly empty collection.
- Rounding each share and then summing does not give the total. Allocate the remainder on purpose.
- Put the unit in the name when the type does not carry it: `timeout_seconds`, `amount_cents`.

## Ordering and pagination

- End every sort used for pagination with a unique column, usually the primary key. Without one,
  `ORDER BY created_at` with `LIMIT`/`OFFSET` repeats some rows and skips others.
- Use keyset pagination when rows change during the traversal, such as a background job paging
  through a live table.
- Never rely on row order without `ORDER BY`.

```sql
-- ❌ ties repeat or skip rows across pages
SELECT id, created_at FROM orders ORDER BY created_at LIMIT 50 OFFSET 100;

-- ✅ the primary key breaks ties
SELECT id, created_at FROM orders ORDER BY created_at, id LIMIT 50 OFFSET 100;
```

## Text

- Normalise user-supplied identifiers to NFC at the boundary. Two byte-different spellings of one
  name compare unequal and bypass a uniqueness check.
- Compare with `casefold()`, not `lower()`.
- Decide whether "length" means bytes, codepoints, or grapheme clusters before truncating.
- Declare the encoding on every read and write. The platform default differs between a laptop and
  a container.
- Trim identifiers and reject control characters.

## Absence and collections

- Test `is None`, not truthiness, wherever `0`, `""`, or `[]` is a legitimate value.
- Never use a mutable default argument: `def f(items=[])`.
- Never depend on set or dict iteration order for output or hashing.
- Test boundaries at 0, 1, n, and n+1. Cover the final partial chunk and the empty input.

## Configuration and startup

- Validate all configuration at startup, before the process reports ready.
- Make the default for a new setting the production-safe value.
- Convert types explicitly. `bool(os.environ["DEBUG"])` is `True` for the string `"false"`.
- Fail startup on a missing required value. Do not substitute a plausible default.

## Resources

- Pair every acquire with a guaranteed release: a context manager, `finally`, or `defer`. Check
  the error path, not only the happy path.
- Do not read an unbounded input into memory. Stream it, or cap it and reject the rest.
- Release connections and file handles on exception, including inside retry loops.
