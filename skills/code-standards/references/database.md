# Database and migrations

> Examples are SQL (PostgreSQL). The principles are language-agnostic. Plan-time review of the
> same ground is `/codebase-eng-review/references/migration-checklist.md`, and the diff-time check
> is the data-safety checklist in `/code-review`. Load those for the full checklists. Query shape and result bounds are in
> `performance.md`.

## Schema

- Put the rule in the database when the database can hold it: `NOT NULL`, `UNIQUE`, foreign keys,
  and `CHECK` constraints. This is ladder rung 4 in `SKILL.md`. Application checks do not stop a
  second writer.
- Use `timestamptz` for time and `numeric` for money. See `correctness.md`.
- Index the columns in `WHERE`, `JOIN`, and `ORDER BY`. Create the index with
  `CREATE INDEX CONCURRENTLY` on a live table.
- Use parameterised queries only. Never build SQL from strings. See `/security-review`.
- Keep transactions short. Make no network call inside one.

## Writing a migration

The old code must run against the new schema, and the new code must run against the old schema,
because a rollout runs both. Spread a breaking change across releases: add, then dual-write, then
backfill, then switch reads, then stop writing the old column, then drop it.

```sql
-- ❌ takes a long lock on a populated table
ALTER TABLE orders ADD COLUMN notes TEXT NOT NULL;

-- ✅ backward-compatible sequence
ALTER TABLE orders ADD COLUMN notes TEXT;                 -- release 1
UPDATE orders SET notes = '' WHERE notes IS NULL;         -- backfill, in chunks
ALTER TABLE orders ALTER COLUMN notes SET NOT NULL;       -- later release
```

- Add a `NOT NULL` constraint in four steps: add nullable, backfill, validate, constrain.
- Ship a column drop or rename in a later release than the code that stops using it. A rename is a
  breaking change in a small diff.
- Never edit a migration that has run anywhere. Add a new one.
- Set `lock_timeout` and `statement_timeout` on the migration session. A blocked migration then
  fails fast and does not queue every later query behind it.
- Check the lock behaviour of each DDL statement for the database version in use. The answer
  changes between versions. `ADD COLUMN ... NOT NULL DEFAULT` rewrites the table on old
  PostgreSQL and is instant on new.
- Write and test the rollback. The code usually rolls back while the migration does not, so test
  that state.

## Writing a backfill

- Run it in chunks. State the chunk size and the ordering key. One `UPDATE` over millions of rows
  holds one long transaction and blocks writes.
- Make it resumable: record progress, and continue after a restart.
- Make it re-runnable: a second run gives the same result.
- Handle rows written during the backfill, with dual-write, a trigger, or a final sweep.
- Throttle on replica lag. Make progress visible and failure alerting.
- Estimate runtime from production row counts, and state the number.

## Verifying

- Run the migration against a production-shaped dataset, not an empty database.
- Define a post-migration integrity check before running it: row counts, nullability, or a
  reconciliation query, with the expected result.
