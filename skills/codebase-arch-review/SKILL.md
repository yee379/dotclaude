---
name: codebase-arch-review
description: Review software or platform architecture for boundaries, data ownership, consistency, failure domains, and deployment topology. Produce evidence-backed findings and significant ADR proposals.
license: MIT
---

# Architecture Review

Assess whether the proposed structure satisfies the intended behavior and operational constraints.
Own boundaries, data ownership, consistency, and failure/deployment topology. Leave implementation
sequencing and detailed test adequacy to `codebase-eng-review`; avoid duplicating its review.
Use platform mode when the change concerns cluster or infrastructure topology.

## Context and scope

Read the request, plan, relevant code/manifests, existing ADRs, and repository conventions. Confirm
which boundaries change and what must remain compatible. Resolve factual questions from source;
ask only for missing constraints or consequential choices. Batch independent decisions and reuse
existing authorization. A review request does not authorize implementing all recommendations.

When a board provides an output path, load
`board-review/references/subagent-protocol.md` from the installed skills directory. Review its
fixed snapshot, write only your assigned findings artifact, and propose plan/ADR changes without
editing shared files. Record unanswered choices for the orchestrator.

## Review dimensions

1. **Boundaries and ownership:** Does each boundary have a coherent responsibility and owner?
   Trace representative flows and shared data. Business capabilities and technical services can
   both be valid boundaries; judge coupling and contracts, not the name alone.
2. **Consistency and data flow:** State invariants, authoritative stores, transaction boundaries,
   ordering, idempotency, and allowed staleness. A TTL is appropriate when the bounded-staleness
   contract and failure behavior are explicit; require invalidation only where correctness needs it.
3. **Failure domains:** Describe what fails together, propagation paths, recovery, and dependencies.
   Check whether retries, queues, or additional services actually improve the required outcome.
4. **Technology choices:** Prefer existing capabilities that meet the requirements. Compare new
   dependencies against complexity, maturity, operability, and migration cost. Search unfamiliar
   options when needed, without requiring a research project for familiar local choices.
5. **Deployment topology:** Check isolation, scaling units, storage/network boundaries, upgrade
   compatibility, and rollback where affected. Do not prescribe microservices, a mesh, or a new
   datastore without a concrete need.

Load [references/arch-instincts.md](references/arch-instincts.md) for additional design heuristics;
treat them as prompts to test against requirements. For platform changes load
[references/platform-mode.md](references/platform-mode.md) and apply only affected dimensions.

Use a diagram when it makes ownership, data flow, or failure propagation easier to assess. A small
change need not produce a service map, failure-domain map, and ADR solely to fill a template.

## Findings and decisions

For each finding give location, violated requirement or concrete failure, impact, evidence, and
the smallest adequate fix. Separate defects from optional alternatives and unverified assumptions.
State effort/risk only to the precision evidence supports. Do not infer a defect from a style
preference or reward larger scope through a numerical completeness score.

Use [references/questioning-protocol.md](references/questioning-protocol.md) for consequential
choices and [references/todo-capture.md](references/todo-capture.md) for deferred work. Record
accepted follow-ups through `prd-workflow`, not a second backlog.

## ADRs and report

Create or amend an ADR only for a significant durable decision and when writing it is within
scope. Prefer the repository format; otherwise use
[references/adr-template.md](references/adr-template.md). Include context, decision, real
alternatives, evidence, costs, and consequences. A legitimate alternative may be rejected on a
trade-off rather than a single fatal flaw. Reuse an already accepted decision without another
confirmation loop. Board reviewers propose ADR text for the single writer.

Report reviewed scope/revision, findings by impact, consequential decisions, and coverage gaps.
No findings is a valid result. An unanswered decision remains open; continue independent review
rather than pretending it was approved. State what remains before readiness can be established.
