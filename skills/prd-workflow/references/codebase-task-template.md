# TODO #<N> — <Feature / Task Title>

> **Priority:** 🟡 P2 — Medium
> **Status:** 🔄 In Progress
> **Branch:** `feat/<slug>`
> **PR:** #<number> (or — if not yet raised)
> **Created:** YYYY-MM-DD
> **Shipped:** — (filled when merged)

<!-- On reaching a terminal status, write the release into the Status line itself:
     `> **Status:** 🚀 Deployed \`0.14.0\` — live in dev and prod as of YYYY-MM-DD`
     or `(no release)` if the deliverable was config or docs only. -->

---

## Provenance

**Raised by:** <the review, closeout, rollout, incident, or board round that produced this task,
with a date where one applies — e.g. `security review 2026-08-21`, `#042 slice 0 closeout`,
`original backlog`>

**References:**
- [#NNN](NNN-slug.md) — <one line on *why*: dependency, blocked-by, or measurably affected. A bare
  list of numbers is not provenance.>

<!-- This section is what makes the task file readable on its own. TODO.md's Provenance and
     Reference columns are pointers to it, never the copy — when they disagree, this file wins. -->

---

## Handoff

<!-- The resume point. Rewrite "Where things stand" and "Next steps" in place. Append to "What
     changed" and "What failed and why". Edit this section in the same commit as the work it
     describes (prd-workflow § The handoff). -->

**As of:** `<short sha>` · YYYY-MM-DD

**Goal:** <what done looks like, in one to three sentences. `## Goals` keeps the verifiable list.>

**Where things stand:** Not started.

**Files involved**

| File | Role | State |
|---|---|---|
| `src/client.py` | Sanitises transport errors | changed, tested |
| `src/resolvers/user.py` | Calls `execute()` | to change in step 3 |

**What changed**

- Slice 1 (`a1b2c3d..e4f5a6b`) — Sanitise in `GraphQLClient.execute`; the raw error is logged first.

**What failed and why**

| Attempt | Why it failed | Try again only if |
|---|---|---|
| Sanitise in each resolver | 7 call sites, and two diverged within a day | The client stops being the single choke point |

**Next steps**

1. Run `/draft-prd`.

---

## Problem Statement

What is wrong or missing today? Show the current (broken) flow.
Include concrete examples of what fails, leaks, or is missing.
Don't describe the solution here — describe the pain.

### What fails today

| Scenario | Current behaviour | Desired behaviour |
|----------|-------------------|-------------------|
| Backend down | Raw IP leaked to LLM | Safe message returned |

---

## Goals

Numbered list of what Done looks like. Each goal should be independently verifiable.

1. Operators see everything — raw errors preserved in logs
2. LLM sees only safe, actionable messages
3. Every sanitisation rule has a unit test

## Non-Goals

What this task deliberately does not do. Prevents scope creep.

## Rationale [optional]

Why this is worth doing now rather than later, and what it is being done instead of. Fill this in
when the task competes for a release slot, was raised by a user or stakeholder rather than by a
review, or displaces something already on `TODO.md`. Omit it for maintenance and follow-up work
where the Problem Statement is the whole argument.

---

## User Stories

One per distinct actor. Keep the acceptance criteria testable — "returns 403", not "handles auth
correctly".

**As an** operator **I want** the raw error in the logs **so that** I can diagnose a failure the
LLM never saw.

- **AC:** `LOG.error` receives the unredacted exception text.
- **AC:** the client response contains no IP address, hostname, or stack frame.

---

## Requirements

### Functional

| ID | Requirement | Verified by |
|---|---|---|
| FR-1 | Every transport error is logged raw before being re-raised | `test_logs_raw_error` |

### Non-functional

| ID | Requirement | Budget | Verified by |
|---|---|---|---|
| NFR-1 | Sanitisation adds no measurable latency to the error path | < 1 ms | `test_sanitise_latency` |

Every row names what verifies it. A requirement with no verifier is a wish.

---

## Design

### Architecture

Where does the fix live and why? One diagram is worth a page of prose.

```
GraphQLClient.execute()
    ├── except TransportQueryError:
    │       LOG.error(raw)                    ← operators see everything
    │       raise CoactAPIError(safe_msg)     ← LLM sees nothing internal
```

### Key Decisions

Record every "we chose X over Y because Z" as you design.

### Trade-offs

What each decision costs, stated as the thing given up rather than as a caveat.

| Decision | Gains | Costs | Accepted because |
|---|---|---|---|
| Sanitise at the client boundary | One choke point, no resolver changes | Loses per-resolver error detail | No resolver needs it today; #045 revisits if one does |

---

## Implementation Plan

Ordered steps. Concrete enough that a fresh pair of hands could execute.

### Step 1 — <file>
What changes and why.

### Step 2 — <file>
...

---

## Implementation Checklist

- [ ] Step 1 done
- [ ] Step 2 done
- [ ] Tests written and passing
- [ ] Docs updated

---

## Problems & Solutions

<!-- The most valuable section. Add entries as you hit walls. -->

### Problem: S3 presigned URLs expire before upload completes on slow connections
**Encountered:** 2026-03-15
**Root cause:** Default 15-minute TTL too short for large files on mobile
**Solution:** Increased TTL to 2 hours; added client-side retry with fresh URL on 403
**Lesson:** Always test with throttled connections before shipping upload flows

---

## Open Questions

Questions that must be answered before or during implementation.
Include a recommended answer so they can be resolved quickly.

1. **Should X or Y?** — Recommendation: X, because Z.

---

## Spike Log

One block per `/spike`, in run order. Write **Why** and **Impact** before the run and the rest
after it. Omit this section when no spike ran. The measured number belongs in Measured facts and a
resulting design choice in Key Decisions. Cite them here as `Spike N` instead of repeating them.

### Spike 1 — <the falsifiable question>

- **Why:** the decision or AC this blocks, and why reading cannot answer it.
- **Impact:** for each verdict, what changes in this task. Viable → …; viable with change → …;
  not viable → …; inconclusive → …. Name the sections: Goals, Non-Goals, requirements and ACs,
  Design, Implementation Plan, priority or effort, Risk Register, status.
- **Verdict:** viable, viable with change, not viable, or inconclusive. Give the control result, and
  `n` and the spread for a measurement.
- **Changed:** each edit made to this task, as before → after, for example
  `AC-3: under 200 ms → under 450 ms (confirmed by the user)`.
- **Scope after:** the Goals and Non-Goals as they now stand, in one line.

---

## Risk Register

| Risk | Likelihood | Impact | Mitigation | Owner |
|---|---|---|---|---|
| Sanitiser strips a message operators rely on | Medium | Low | Raw text stays in logs; mitigation is the design | — |

Carry the residual risk explicitly. A register where every risk is mitigated to zero was not
written honestly.

---

## Definition of Done

- [ ] Every FR and NFR row has a passing verifier
- [ ] Every Goal is independently demonstrable
- [ ] Tests cover the failure path, not only the happy path
- [ ] Docs updated per `/doc-review`
- [ ] No open question left unresolved
- [ ] Shipped release written into the Status line

Distinct from the Implementation Checklist: that tracks steps taken, this states the condition the
work has to satisfy.

---

## Measured facts — measured YYYY-MM-DD, re-derive before implementing

Every value someone could otherwise guess, with the command that produced it. Re-run these before
implementing; a measured fact decays.

| Fact | Value | Command | Measured |
|---|---|---|---|
| Call sites of `GraphQLClient.execute` | 7 | `rg -c 'execute\(' src/` | YYYY-MM-DD |

---

## Board Review

> *Populated by `/board-review` after the board completes. Do not fill manually.*

**Verdict:** CLEAR TO BUILD | CLEAR WITH WARNINGS | BLOCKED | UNSTABLE
**Date:** YYYY-MM-DD
**Rounds:** N

| Reviewer | Result | Amended | Key findings |
|---|---|---|---|
| research | — | — | — |
| codebase-arch-review | — | — | — |
| codebase-eng-review | — | — | — |
| doc-review | — | — | — |
| security-review | — | — | — |

**Accepted warnings:** none
**ADRs written:** 0

---

## Relationship to Other Tasks

Which items does this depend on, unblock, or interact with?

- **#001 (User Auth):** Must be shipped before photo upload — auth required to associate photos with users.
- **#003 (Billing):** Independent, no dependency.
