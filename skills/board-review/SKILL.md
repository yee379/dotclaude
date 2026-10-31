---
name: board-review
description: Review a concrete software or platform plan with relevant independent specialists, reconcile proposed changes as a single writer, and verify readiness. Use when board review or a design gate is requested.
metadata:
  origin: ECC
---

# Board Review

Review a concrete plan using the relevant specialists, reconcile findings, and state whether it
is ready to build or apply. Invocation authorizes this review workflow, including independent
reviewer delegation when available; it does not authorize implementation or deployment.
Board review is optional outside tasks or project policies that explicitly require it.

## 1. Establish the review input

Read the task/plan, user constraints, relevant source/manifests, and earlier review decisions.
For software, load [references/codebase-board.md](references/codebase-board.md); for infrastructure,
load [references/platform-board.md](references/platform-board.md). Select reviewers by actual
impact and record meaningful omissions. A missing domain is not automatically a pass.

If no usable plan exists, gather enough context to identify the missing design and use
`draft-prd` if needed. Do not require its exact template when another concrete plan is provided.
Check factual assumptions and plan consistency before dispatch. Run safe read-only checks where
possible; mark assumptions and unavailable evidence instead of manufacturing certainty.

Record the source revision and a digest or immutable copy of the plan. Use this same snapshot for
every reviewer in a round. Supply relevant sections plus access to the complete snapshot and
source; excerpts must not hide cross-domain contracts or assumptions.

## 2. Dispatch independent reviewers

Use available delegation capabilities and concurrency limits, inheriting the session model unless
an authorized routing policy says otherwise. If delegation is unavailable, perform the domains
sequentially and disclose that the review was not independent. Do not request tools, model IDs,
background flags, or memory services merely because another host supports them.

Give each reviewer the plan snapshot, source revision, scope, prior findings, and its own output
path under `todo/review/<slug>/round-N-<code>.md`. Require
[references/subagent-protocol.md](references/subagent-protocol.md).

**Reviewers do not edit the shared plan, source, task index, or one another's output.** They write
findings, decision requests, and proposed amendments to their own artifacts. This contract takes
precedence over a member skill's ordinary instruction to edit a plan or write an ADR. Proposed
ADRs and test-plan changes remain proposals until the orchestrator applies them.

Wait using host completion notifications or supported wait tools; do not busy-poll files. Preserve
partial findings if a reviewer fails. Missing/incomplete required review cannot silently clear.

## 3. Reconcile as the single writer

Read every result, verify evidence, merge duplicates, and resolve conflicting proposals. Findings
need a location, concrete failure or violated requirement, impact, and a proposed fix. Distinguish
confirmed defects, unverified leads, optional opportunities, and coverage gaps. Apply severity by
impact, not by the section that discovered it. Record consequential unanswered decisions; do not
invent approval or accepted risk.

Apply accepted corrections to the plan sequentially. Before writing, check that the source plan
has not changed since the snapshot; reconcile external edits without overwriting them. Record
what changed, why, and the originating finding. Keep scope aligned with the user's requirements.
Ask only when a consequential choice lacks authorization or evidence; batch independent choices.

## 4. Verify amendments

Allow up to three review rounds by default. Re-review the domains and contracts affected by
substantive changes against a new snapshot. Carry forward unaffected passes with their reviewed
revision and rationale. A mechanical correction may close with a direct factual check when it
cannot change behavior. No round may ignore a newly discovered correctness or security defect.

Clear only when required domains cover the current plan and no blocker remains. Do not demand
that unaffected reviewers repeat the same work in the same numbered round. If substantive
changes still lack verification at the limit, report UNSTABLE with the remaining work; do not
convert an incomplete review into a pass to meet the round budget.

## 5. Persist and report

Retain all round artifacts or an equivalent complete finding/decision history with evidence.
Link artifacts from the task's Board Review section and summarize the final decisions there.
Do not delete earlier rounds after retaining only final summaries. Mark superseded findings and
their resolution rather than losing their rationale.

Use these verdicts:

- **CLEAR TO BUILD / CLEAR TO APPLY:** required review complete, no unresolved blockers or warnings.
- **CLEAR WITH WARNINGS:** no unresolved blockers; list nonblocking issues and any explicitly
  accepted risks. Do not imply a risk was accepted merely because it was reported.
- **BLOCKED:** unresolved defects or consequential decisions prevent proceeding under this review.
- **UNSTABLE:** the review budget ended before changed design could be verified.

Keep member status tokens `PASS`, `PASS WITH WARNINGS`, `FAIL`, and `IN PROGRESS` compatible with
existing helper scripts. Mark a tracked plan Reviewed only after clearance; otherwise leave it
Open with the unresolved gate recorded. This does not make review mandatory for other Open tasks.

Report the reviewed revision, domains covered/omitted, blockers/warnings, key amendments, and
artifact links. Use `prd-workflow` for accepted follow-ups. Do not push, merge, or deploy merely
because a board cleared the plan.
