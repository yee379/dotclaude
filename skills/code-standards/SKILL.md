---
name: code-standards
description: Choose the smallest clear implementation satisfying accepted requirements. Use for coding scope, reuse, maintainability, correctness, and focused refactoring.
metadata:
  origin: ECC
---

# Coding Standards

Choose the smallest clear implementation that satisfies all accepted requirements. Minimality
reduces unnecessary code; it does not authorize skipping requested behavior, validation,
accessibility, security, or error handling. Follow established repository conventions.

## Understand before changing

Read the request and affected flow. For a bug, reproduce or otherwise establish the failure and
trace affected callers before selecting the fix. Distinguish the root cause from one symptom.
Do not put a guard in shared code until its contract actually requires that guard.

## Reuse ladder

Prefer, in order, an existing repository capability, the standard library, a native platform
feature, or an already installed dependency that meets the requirements. Add a new dependency
only when its benefit justifies maintenance and compatibility cost. Research unfamiliar choices
when needed; ordinary local reuse does not require a separate research workflow.

Then write the minimum adequate code. Prefer readable control flow over a compressed one-liner.
Extract shared knowledge when it is genuinely the same rule; similar syntax for different
requirements does not require abstraction. Avoid speculative factories, wrappers, configuration,
or extension points. An interface with one implementation may still be useful at a real trust,
resource, or testing boundary; justify it by that purpose.

## Correctness and failure behavior

Validate at trust boundaries and preserve invariants. Types do not validate untrusted runtime
data. Handle meaningful failure paths without swallowing errors or exposing secrets. Preserve
resource lifetimes, transaction boundaries, cancellation, and error context. Mark deliberate
simplifications with the real limit when it matters to future maintainers.

Load the applicable reference before working in these areas:

| Area | Guidance |
|---|---|
| Names | [references/naming-conventions.md](references/naming-conventions.md) |
| Types, immutability, errors, async | [references/patterns.md](references/patterns.md) |
| API contracts and input validation | [references/api-design.md](references/api-design.md) |
| File and route layout | [references/project-structure.md](references/project-structure.md) |
| Comments | [references/comments.md](references/comments.md) |
| Query shape and bounded results | [references/performance.md](references/performance.md) |
| Timeouts, retries, idempotency, logging | [references/failure-paths.md](references/failure-paths.md) |
| Time, money, ordering, absence, resources | [references/correctness.md](references/correctness.md) |
| Schema, migrations, backfills | [references/database.md](references/database.md) |
| Refactoring | [references/refactoring.md](references/refactoring.md) |
| Maintainability smells | [references/code-smells.md](references/code-smells.md) |

## Scope discipline

Change what the accepted task requires, including necessary supporting changes. Preserve unrelated
user edits. Report adjacent problems without silently adding them to the implementation. Do not
trade correctness for the shortest diff or hide an incomplete feature behind a smaller alternative.

After implementation, remove unused code and duplication introduced by this change. Avoid unrelated
cleanup. Use `tdd-standards` for behavior-focused verification and the matching language skill for
language-specific rules; those skills do not override explicit user requirements or project policy.
Reversible, low-impact edits may be verified by inspection or existing checks when new tests would
only repeat their implementation.

## Finish

Run checks appropriate to the changed behavior and inspect the final diff. Report the result,
meaningful validation, and material limitations. The explanation's length follows the user's needs,
not the number of code lines. Do not automatically push, merge, or deploy implementation work.
