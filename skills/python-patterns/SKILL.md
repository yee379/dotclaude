---
name: python-patterns
description: Python guidance for types, errors, resource lifetimes, async behavior, configuration, and pytest. Includes adaptable FastAPI and SQLAlchemy templates.
license: MIT
---

# Python Patterns

Use idiomatic Python for the repository's supported versions and existing framework. Keep pure
domain logic separate from I/O where that clarifies behavior; do not impose a layered service
architecture or new framework on a small project.

## Types and data

Use annotations for useful contracts and narrow optional/union values. Prefer built-in collection
types and `collections.abc` for the supported Python version. Types do not validate untrusted
input. Dataclasses suit internal records; use the project's validation models at API/config
boundaries. Mutable defaults need the framework's correct factory/copy behavior.

Docstrings explain units, constraints, side effects, ordering, and raised errors that the signature
cannot express. Avoid repeating parameter names and types as prose.

## Errors and resources

Distinguish absent records, rejected domain operations, and unavailable infrastructure. Check the
actual missing-record result before raising NotFound; do not convert every DatabaseError to a 404.
Chain exceptions with `raise ... from ...` when translating with useful context. Preserve
cancellation and meaningful operational failures.

Use context managers for files, transactions, sessions, and clients. Protect cleanup with
`finally`, including partial startup failure. For multiple dependent resources, use nested
contexts or `AsyncExitStack` so earlier acquisitions are released if a later acquisition fails.
Do not assume code after an async-contextmanager yield always runs on an exception.

## Async and background work

Avoid blocking I/O in async handlers. Run independent operations concurrently when their resource
ownership permits it; a shared mutable database session may prohibit concurrent use. Bound
concurrency and memory for large batches. Decide whether sibling tasks should continue after
failure; use structured task lifetime/cancellation where supported and appropriate.

In-process background tasks suit disposable best-effort work. Durable business operations need a
recovery-capable queue or job mechanism with idempotency and delivery semantics; adopting a queue
library alone does not guarantee exactly-once processing.

## Frameworks, structure, and configuration

Keep the existing stack. For a new service, choose validation, dependency injection, lifecycle,
and auth boundaries explicitly. FastAPI/Pydantic are examples, not universal requirements.
Configuration should validate at a clear startup boundary and support test overrides; avoid
unnecessary import-time network access or global side effects.

Load [references/project-structure.md](references/project-structure.md) only when organizing a
service; adapt its layers to actual complexity. Load
[references/pyproject-template.toml](references/pyproject-template.toml) for a starting configuration,
then match Python versions, dependencies, and checks to the repository.

## Testing and tooling

Use `tdd-standards` for test selection and repository coverage thresholds. Load
[references/conftest-template.py](references/conftest-template.py) for an async FastAPI/SQLAlchemy
fixture example; supply the explicitly marked application imports. Start app lifespan when its
startup state matters, restore dependency overrides in `finally`, and release database resources.
Use the production database engine for semantics that SQLite cannot faithfully represent.

With uv, `[dependency-groups].dev` pairs with `uv add --dev` and is installed by default by
`uv sync`; optional published extras use a different mechanism (`uv sync --extra <name>`).
Preserve the project's existing package manager. Run tools in its environment, for example:

```sh
uv run ruff check .
uv run ruff format --check .
uv run mypy src/
uv run pytest
```

Use read-only checks for review; automatic fixes change files and belong to an editing task.
Run applicable tests/checks and report their limits. Template code must be adapted and validated;
do not claim it runs before the application imports and dependency versions are supplied.
