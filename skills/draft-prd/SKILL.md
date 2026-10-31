---
name: draft-prd
description: Plan software or infrastructure changes with evidence, acceptance criteria,
  delivery sequencing, and proportionate verification. Use for PRDs, system design,
  and explicitly requested Grill Mode.
metadata:
  metadata:
  triggers:
    - 'plan #\d+'
    - plan \d+
    - 'plan todo #?\d+'
    - /draft-prd
    - write a prd
    - write-a-prd
    - create a prd
    - product requirements document
    - platform \d+
    - 'platform #\d+'
    - grill me
    - grill this
    - /grill-me
    - stress-test this plan
    - interview me about
---

# Draft PRD

Turn an intended change into a plan another contributor can implement and verify. Use codebase
mode for software and platform mode for infrastructure. Scale detail to uncertainty and impact;
a small fix may need only a problem statement, acceptance criteria, and a verification plan.

## Start from existing context

Read the request, relevant code or manifests, existing task, and repository conventions. Reuse
accepted decisions and session authorization. Resolve factual questions from available evidence.
Ask for missing constraints or consequential preferences; batch independent questions and keep
working on unaffected parts. Do not repeat an interview the user has already answered.

For explicitly requested **Grill Mode**, probe one dependent decision at a time, challenge its
assumptions, and record locked decisions, revisions, and remaining questions. Otherwise use the
ordinary planning flow below. Discovery categories, not a script to recite:
[references/discovery-questions.md](references/discovery-questions.md).

## 1. Frame the problem

State the current behavior, intended outcome, affected actors, constraints, and non-goals.
Include user stories only when they clarify distinct needs. Distinguish verified facts,
derivations, and assumptions. Give commands or sources for facts likely to change.

Search existing code, platform capabilities, and installed dependencies before proposing new
machinery. Research unfamiliar choices when needed; use an available research skill or tools.
Do not turn ordinary planning into a mandatory dependency survey.

## 2. Define requirements and feasibility

Give each requirement an observable acceptance criterion and a way to verify it. State budgets
only when they are requirements or measurements; do not invent precision.

- Codebase: behavior, interfaces, relevant failure paths, and compatibility constraints.
- Platform: target context/namespace, resource needs, dependencies, quotas, storage, and network
  boundaries. Measure the affected capacity rather than assuming headroom.

Read [references/feasibility-checks.md](references/feasibility-checks.md) for feasibility risks.
Run relevant read-only checks and safe experiments. Record unavailable checks as gaps with a
resolution step; distinguish those from confirmed failures. Live mutations need their own scope
and authorization even when planning is authorized.

## 3. Design the change

Describe affected modules or topology, data ownership, interfaces, error behavior, dependencies,
and the invariant each delivery slice preserves. Include a diagram when it clarifies a boundary
or flow. Evaluate alternatives against the actual constraints, including their costs.

For significant durable decisions, use the repository's ADR convention; if none exists, consult
`codebase-arch-review/references/adr-template.md` in the installed skills directory. Do not create
an ADR for every routine choice. State the evidence for rejecting an alternative without
pretending every trade-off has a single disqualifying fact.

When relevant, cover migrations, retries/idempotency, concurrency, rollout, observability,
security, and rollback. Load only the applicable guidance:

- [references/migration-checklist.md](references/migration-checklist.md) and
  [references/migration-template.md](references/migration-template.md): replacing or migrating state.
- [references/smoke-test-template.md](references/smoke-test-template.md): platform rollout checks.
- [references/precision-rules.md](references/precision-rules.md): detailed consistency checks.
- [references/prd-examples.md](references/prd-examples.md): examples when a format is needed.

## 4. Sequence delivery and verification

Order implementation steps by real dependencies. Each slice has a concrete result and check;
do not prescribe an arbitrary number of commits or modules. Name affected documentation and
relevant unit, integration, end-to-end, or operational checks. Choose test layers by behavior
and risk, using repository conventions and available infrastructure.

List open decisions, residual risks, and who or what resolves them. Define done in terms of the
accepted outcome. Load testing, security, performance, or release guidance only when applicable;
not every change needs load tests, a feature flag, or a production rollout.

## 5. Review and persist

Check the plan against the source and against itself: interfaces agree, paths resolve, examples
match requirements, dependencies are ordered, and every acceptance criterion has a verifier.
Summarize remaining assumptions and consequential decisions without repeating the plan.

When tracking in `todo/`, use `prd-workflow` and its codebase/platform task template. Update the
existing sections rather than appending duplicate designs. A completed plan may be `⬜ Open`.
**Board review is optional unless the user or applicable project policy requires it.** An Open
task can proceed directly to implementation when sufficiently specified; planning does not
authorize deployment. Never mark a plan Reviewed without an actual review.
