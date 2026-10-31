---
name: code-review
description: Review code or infrastructure diffs for demonstrated correctness, security, data, concurrency, operational, and test defects. Classify findings by impact and report verification limits.
license: MIT
---

# Code Review

Review the intended behavior and changed contracts for correctness, security, data safety, and
operational regressions. Read the request/PR, relevant diff, surrounding implementation, tests,
and repository conventions. Record the reviewed revision and comparison range.

## Scope and passes

First inspect correctness, authorization, data integrity, races, and failure behavior. Then inspect
applicable performance, infrastructure, GraphQL, test, and maintainability concerns. Pass order
prioritizes attention; **any section may reveal a blocker**. Severity follows demonstrated impact,
not a checklist category. Review only relevant domains unless a full audit is requested.

On re-review, check prior findings and changed behavior, including affected callers, contracts,
and unchanged code needed to establish correctness. Do not forbid examining unchanged context.

## Checklist

- **Behavior:** accepted requirements, empty/zero/negative values, boundaries, new state/enum
  handling, ordering, and compatibility. A default branch that raises is not proof every required
  enum behavior has been implemented.
- **Security:** trust boundaries, input validation, parameterized queries, authentication and
  effective authorization, tenant isolation, sensitive logs/errors, and secret handling. Use
  `security-review` for a deeper threat model or adversarial audit when needed.
- **Data:** transaction scope, positive/valid amounts, migration compatibility, backfill limits,
  constraints, indexes, and rollback. A conditional single-row update is not a multi-step transaction.
- **Concurrency:** check-then-act races, shared state, locking, idempotency, cancellation, and
  task/resource lifetime. Verify the database driver's actual result and transaction semantics.
- **Failure paths:** partial side effects, outages versus missing records, timeouts, retries,
  leaked internals, and reliable cleanup. Do not convert every infrastructure error to a 404.
- **Performance:** bounded queries/work, N+1, blocking event-loop I/O, memory, and amplification.
  Support optimization findings with a concrete cost or failure scenario.
- **Infrastructure:** immutable artifact references where required, resource budgets, applicable
  probes, draining, identity/RBAC, secrets, network boundaries, and rollout safety. Avoid invented
  resource values or mandatory probes/PDBs for workloads that do not need them.
- **GraphQL:** request-scoped loaders, bounded expensive fields, authorization on protected access
  paths, schema/error compatibility, and subscription isolation.
- **Tests:** meaningful assertions for changed rules and relevant failure paths, realistic fixtures,
  regressions that would fail before the fix, and remaining coverage gaps.
- **Maintainability:** unnecessary code, duplicated rules, misleading names/comments, accidental
  coupling, and inconsistency with local conventions. Style preferences alone are not defects.

Load [references/correctness-examples.md](references/correctness-examples.md) when reviewing
multi-step transfers or filesystem containment. Consult `code-standards` references and matching
language skills only for the domains the change actually touches.

## Evidence and severity

Before reporting, re-read the candidate in context and trace a concrete failure scenario. Include
location, trigger/preconditions, impact, and a specific fix. If an important fact is unknown,
record a coverage gap or question rather than presenting a hypothetical exploit as confirmed.

- **CRITICAL:** a demonstrated defect whose impact prevents safe/correct merge under project policy.
- **WARNING:** a real issue that should be addressed or explicitly deferred with rationale.
- **INFO:** a useful nonblocking improvement or limitation.

Do not lower severity because a finding appeared in the second pass. Do not inflate severity to
compensate for incomplete investigation. Follow an applicable repository severity scheme instead
when one exists, and state how it maps to the merge decision.

## Report and gate

List findings by impact, with `file:line`, evidence, and fix. Then state reviewed scope/revision,
meaningful checks run, and validation gaps. A clean review is valid; do not invent findings.

A readiness statement requires no unresolved blockers and completion of applicable project checks.
Distinguish static inspection, executed checks, and unavailable checks. Do not claim approval or
production readiness beyond the scope actually reviewed. Review does not itself authorize edits,
merge, deployment, or acceptance of a material risk.
