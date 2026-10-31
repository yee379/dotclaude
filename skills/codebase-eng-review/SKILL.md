---
name: codebase-eng-review
description: Review implementation plans for interfaces, sequencing, failure behavior, test adequacy, performance, and migration mechanics. Use to assess engineering feasibility and verification.
license: MIT
---

# Engineering Plan Review

Assess whether a plan can be implemented correctly and verified with the stated resources.
Own interface contracts, implementation sequencing, failure behavior, test adequacy, and migration
mechanics. Refer structural boundary decisions to `codebase-arch-review` instead of repeating its
full review. Scale review depth to the affected behavior and risk.

## Establish context

Read the intended outcome, acceptance criteria, plan, relevant source/manifests, tests, and project
conventions. Check existing solutions before adding custom machinery. Challenge unnecessary scope
without substituting an incomplete implementation for the user's accepted requirements.

Resolve factual questions from evidence. Ask only for missing constraints or consequential
preferences; batch independent decisions and reuse prior answers. Continue unaffected review
while a decision is pending. Do not require a question after every section or finding.

When dispatched by a board with an output path, load
`board-review/references/subagent-protocol.md` from the installed skills directory. Read the fixed
snapshot and write only the assigned artifact. Propose plan/test changes; do not edit shared files.

## Review dimensions

- **Interfaces and flow:** types/schemas, callers, authorization boundaries, error contracts,
  ownership of side effects, and backward compatibility. Trace a representative request/job.
  Load [references/interface-design.md](references/interface-design.md) for changed interfaces.
- **Sequencing:** dependency order, independently verifiable slices, rollout constraints, and
  intermediate states. Structural and behavior changes may share a commit if clear and safe;
  use separate commits when they improve review or rollback, not as a universal rule.
- **Verification:** map acceptance criteria to meaningful checks and cover relevant failure paths.
  Load [references/test-adequacy-rubric.md](references/test-adequacy-rubric.md). Check assertions,
  isolation, realistic boundaries, and whether the test fails for the intended defect.
- **Resilience:** timeouts, retries, idempotency, partial failure, concurrency, and recovery when
  affected. Load [references/resilience-review.md](references/resilience-review.md).
- **Performance/cost:** bound queries and work, identify amplification or resource risks, and use
  measurements for proposed optimization. Load
  [references/performance-review.md](references/performance-review.md) when relevant.
- **Observability:** for changed runtime behavior, can operators detect and diagnose its meaningful
  failures? Load [references/observability-review.md](references/observability-review.md). A prose
  change does not automatically need new telemetry.
- **Correctness:** inspect applicable time, money, ordering, absence, and resource-lifetime cases.
  Load [references/correctness-classics.md](references/correctness-classics.md) as needed.
- **Migration/upgrade:** compatible intermediate versions, data conversion, backfill, cutover,
  rollback/roll-forward, and verification. Load
  [references/migration-checklist.md](references/migration-checklist.md) for transitions.

For prompt/model/tool/retrieval changes, identify affected evals, representative cases, and a
baseline. Do not invent an eval result or force a new framework when existing checks suffice.

## Verification artifact

Use a compact matrix appropriate to the work, not a web-pages-only template:

| Behavior / invariant | Trigger or failure | Expected result | Verification |
|---|---|---|---|
| <accepted outcome> | <input, event, or operating condition> | <observable result> | <test or check> |

Use diagrams when they clarify complex flows or coverage. Select unit, integration, E2E, and
operational checks by their ability to verify the requirement; every change need not use all.

## Findings and completion

For each defect state location, evidence, concrete failure, impact, and a fix. Optional
improvements remain separate from blockers. Check changed code and affected callers/contracts,
not only new lines. Do not use a class/file count or arbitrary productivity multiplier as proof
that the plan is overbuilt or that a larger option is cheap.

For consequential choices and accepted follow-ups, use the questioning and TODO-capture
references in `codebase-arch-review`; route tracked work through `prd-workflow` and `TODO.md`.
Do not expand implementation scope merely because a review found another opportunity.

Report reviewed scope/revision, blocking issues, nonblocking recommendations, verification plan,
and unanswered decisions or coverage gaps. A clean review is valid. Re-review affected behavior
after substantive changes; do not demand unrelated sections repeat their passes.
