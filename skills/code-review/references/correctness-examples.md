# Correctness Examples

## Multi-step transfer: asyncpg / PostgreSQL

Illustrative application fragment: `pool` is an asyncpg pool, `amount` is a validated Decimal or
integer minor-unit amount, and IDs identify authorized accounts. Supply domain exception types.
The transaction, not just the conditional debit, makes both updates all-or-nothing.

```python
async def transfer(pool, from_id, to_id, amount):
    if amount <= 0 or from_id == to_id:
        raise ValueError("positive amount and distinct accounts required")
    async with pool.acquire() as conn:
        async with conn.transaction():
            debited_id = await conn.fetchval(
                "UPDATE accounts SET balance = balance - $1 "
                "WHERE id = $2 AND balance >= $1 RETURNING id",
                amount, from_id,
            )
            if debited_id is None:
                raise InsufficientFundsError()
            credited_id = await conn.fetchval(
                "UPDATE accounts SET balance = balance + $1 WHERE id = $2 RETURNING id",
                amount, to_id,
            )
            if credited_id is None:
                raise AccountNotFoundError(to_id)
```

A production transfer also needs applicable authorization, precision/range rules, request
idempotency, and a deadlock/retry policy. Do not blindly retry an externally visible side effect.
See https://www.postgresql.org/docs/current/tutorial-transactions.html.

## Filesystem containment

Removing directory components with `Path(input).name` does not prevent symlink escape. Resolve
and check containment when symlinks are permitted, and reject paths outside the allowed root.
For attacker-writable directories, a check followed by open may still race: use platform-supported
directory-relative/no-follow operations or another design that preserves the boundary atomically.
Python `assert` can be disabled and is not a security validation mechanism.
