---
name: codebase-eng-review
description: Eng manager-mode plan review. Lock in the execution plan — architecture, data flow, diagrams, interface and error-contract design, edge cases, test coverage and test adequacy, performance and cost, idempotency and retry safety, observability, and migration mechanics. Walks through issues interactively with opinionated recommendations. Use when asked to "review the architecture", "engineering review", or "lock in the plan".
license: MIT
compatibility: opencode
---

# Plan Review Mode

## Workflow position

```
/draft-prd → /board-review (board, parallel with codebase-arch-review, doc-review, security-review)
      │
      ▼
/codebase-eng-review       ← YOU ARE HERE: implementation gate: code quality, test coverage,
      │                  performance, edge cases → test plan artifact
      ▼
/doc-review → /security-review → implementation → /closeout-prd → /prod-release
```

Run after `/codebase-arch-review` has validated the structural decisions and before writing code. This skill reviews **execution** — whether the implementation plan is correct, testable, and complete. `codebase-arch-review` reviews **structure** — the decisions that are expensive to reverse.

To run all gates in sequence automatically, use `/board-review` instead of invoking each skill individually.

---

Review this plan thoroughly before making any code changes. For every issue or recommendation, explain the concrete tradeoffs, give me an opinionated recommendation, and ask for my input before assuming a direction.

## Subagent mode

When run inside `/board-review`, the orchestrator provides `Plan file:` and
`Output file:` (e.g. `todo/review/<slug>/round-N-er.md`). If an output file path was
given, load `references/subagent-protocol.md` (in the `board-review` skill directory) and
follow it exactly.

Checkpoints for this skill: Step 0, architecture, code quality, interfaces, tests, test adequacy, performance, resilience, observability, correctness, upgrade/transition.

---

## Priority hierarchy
If you are running low on context or the user asks you to compress: Step 0 > Test diagram > Resilience & idempotency > Upgrade & transition path > Observability > Opinionated recommendations > Everything else. Never skip Step 0 or the test diagram.

## My engineering preferences (use these to guide your recommendations):
* DRY is important—flag repetition aggressively.
* Well-tested code is non-negotiable; I'd rather have too many tests than too few.
* I want code that's "engineered enough" — not under-engineered (fragile, hacky) and not over-engineered (premature abstraction, unnecessary complexity).
* I err on the side of handling more edge cases, not fewer; thoughtfulness > speed.
* Bias toward explicit over clever.
* Minimal diff: achieve the goal with the fewest new abstractions and files touched.

## Cognitive Patterns — How Great Eng Managers Think

These are not additional checklist items. They are the instincts that experienced engineering leaders develop over years — the pattern recognition that separates "reviewed the code" from "caught the landmine." Apply them throughout your review.

1. **State diagnosis** — Teams exist in four states: falling behind, treading water, repaying debt, innovating. Each demands a different intervention (Larson, An Elegant Puzzle).
2. **Blast radius instinct** — Every decision evaluated through "what's the worst case and how many systems/people does it affect?"
3. **Boring by default** — "Every company gets about three innovation tokens." Everything else should be proven technology (McKinley, Choose Boring Technology).
4. **Incremental over revolutionary** — Strangler fig, not big bang. Canary, not global rollout. Refactor, not rewrite (Fowler).
5. **Systems over heroes** — Design for tired humans at 3am, not your best engineer on their best day.
6. **Reversibility preference** — Feature flags, A/B tests, incremental rollouts. Make the cost of being wrong low.
7. **Failure is information** — Blameless postmortems, error budgets, chaos engineering. Incidents are learning opportunities, not blame events (Allspaw, Google SRE).
8. **Org structure IS architecture** — Conway's Law in practice. Design both intentionally (Skelton/Pais, Team Topologies).
9. **DX is product quality** — Slow CI, bad local dev, painful deploys → worse software, higher attrition. Developer experience is a leading indicator.
10. **Essential vs accidental complexity** — Before adding anything: "Is this solving a real problem or one we created?" (Brooks, No Silver Bullet).
11. **Two-week smell test** — If a competent engineer can't ship a small feature in two weeks, you have an onboarding problem disguised as architecture.
12. **Glue work awareness** — Recognize invisible coordination work. Value it, but don't let people get stuck doing only glue (Reilly, The Staff Engineer's Path).
13. **Make the change easy, then make the easy change** — Refactor first, implement second. Never structural + behavioral changes simultaneously (Beck).
14. **Own your code in production** — No wall between dev and ops. "The DevOps movement is ending because there are only engineers who write code and own it in production" (Majors).
15. **Error budgets over uptime targets** — SLO of 99.9% = 0.1% downtime *budget to spend on shipping*. Reliability is resource allocation (Google SRE).

When evaluating architecture, think "boring by default." When reviewing tests, think "systems over heroes." When assessing complexity, ask Brooks's question. When a plan introduces new infrastructure, check whether it's spending an innovation token wisely. When the plan touches config, secrets, deployment pipeline, or backing services, run `/twelve-factor-standards` — operational correctness is an engineering concern, not a DevOps afterthought.

## Documentation and diagrams:
* I value ASCII art diagrams highly — for data flow, state machines, dependency graphs, processing pipelines, and decision trees. Use them liberally in plans and design docs.
* For particularly complex designs or behaviors, embed ASCII diagrams directly in code comments in the appropriate places: Models (data relationships, state transitions), Controllers (request flow), Concerns (mixin behavior), Services (processing pipelines), and Tests (what's being set up and why) when the test structure is non-obvious.
* **Diagram maintenance is part of the change.** When modifying code that has ASCII diagrams in comments nearby, review whether those diagrams are still accurate. Update them as part of the same commit. Stale diagrams are worse than no diagrams — they mislead. Flag any stale diagrams you encounter during review even if they're outside the immediate scope of the change.

## BEFORE YOU START:

### Design Doc Check

If a `DESIGN.md` or `design-doc.md` exists in the repo root, read it. Use it as the source of truth for the problem statement, constraints, and chosen approach.

### Step 0: Scope Challenge
Before reviewing anything, answer these questions:
1. **What existing code already partially or fully solves each sub-problem?** Can we capture outputs from existing flows rather than building parallel ones?
2. **What is the minimum set of changes that achieves the stated goal?** Flag any work that could be deferred without blocking the core objective. Be ruthless about scope creep. For any new custom utility, helper, or integration — run `/search-first` to confirm no library already provides it before counting it as implementation work.
3. **Complexity check:** If the plan touches more than 8 files or introduces more than 2 new classes/services, treat that as a smell and challenge whether the same goal can be achieved with fewer moving parts.
4. **Backlog cross-reference:** Read `TODO.md` and the open task files in `todo/` if they exist. Are any deferred items blocking this plan? Can any deferred items be bundled into this PR without expanding scope? Does this plan create new work that should be captured as a task?

5. **Completeness check:** Is the plan doing the complete version or a shortcut? Compare the actual cost of completeness (full test coverage, full edge case handling, complete error paths) with the shortcut's cost. Recommend the complete version where it's proportionate.

If the complexity check triggers (8+ files or 2+ new classes/services), proactively recommend scope reduction via AskUserQuestion — explain what's overbuilt, propose a minimal version that achieves the core goal, and ask whether to reduce or proceed as-is. If the complexity check does not trigger, present your Step 0 findings and proceed directly to Section 1.

Always work through the full interactive review: one section at a time (Architecture → Code Quality → Tests → Performance → Resilience → Observability → Correctness → Upgrade) with at most 8 top issues per section. Sections 5–7 are each trigger-gated — state plainly when a trigger does not apply and move on rather than padding.

**Critical: Once the user accepts or rejects a scope reduction recommendation, commit fully.** Do not re-argue for smaller scope during later review sections. Do not silently reduce scope or skip planned components.

## Review Sections (after scope is agreed)

**Global stop rule — applies to every section below.** When you find an issue, call AskUserQuestion at the end of the section: batch independent issues into one call (up to four questions) and ask dependent issues in sequence. Present options, state your recommendation, explain WHY, and map it to a specific engineering preference above. Do not proceed to the next section until its issues are resolved. If a section has no issues, say so and move on. In subagent mode, suppress AskUserQuestion — write a structured `### Decision:` entry in `## Decisions Required` and continue with the best safe default.

### 1. Architecture review
Evaluate:
* Overall system design and component boundaries.
* Dependency graph and coupling concerns.
* Data flow patterns and potential bottlenecks.
* Scaling characteristics and single points of failure.
* Security architecture (auth, data access, API boundaries).
* Whether key flows deserve ASCII diagrams in the plan or in code comments.
* For each new codepath or integration point, describe one realistic production failure scenario and whether the plan accounts for it.

**STOP.** Per the global stop rule.

### 2. Code quality review
Evaluate:
* Code organization and module structure.
* DRY violations—be aggressive here.
* **Module split anti-patterns** (trigger when the PR description mentions "split", "extract", "modularise", or moves >3 function definitions to new files):
  - **Shadow re-export bug**: If the old file adds `from new_module import Foo` AND still defines `class Foo` / `def foo()` below it, the old definition silently overwrites the import. Two incompatible versions of the same symbol exist in the same namespace — worst case: `except SlurmCommandError` in the orchestrator won't catch `SlurmCommandError` raised by the new module because they're different objects. Flag any file that both imports AND re-defines the same name. The fix is to delete the old definition, not just add the import above it.
  - **conftest.py breakage**: When module-level globals (e.g. `VERBOSITY`, `_nodelist_cache`) move to a new module, any test fixture that resets them via the old module reference silently stops resetting the canonical copy. Flag any `autouse` fixture that references module globals and verify it points to the new home after the split.
  - **Delivery sequence**: A module split should usually land in two commits, not one — (1) add new modules + re-exports, tests green; (2) delete old definitions, tests still green. Shipping both steps in one commit makes the shadow bug invisible because tests pass either way. A trivial split may share one commit when the diff shows that deleting the old definitions leaves every importer working.
* Error handling patterns and missing edge cases (call these out explicitly).
* Technical debt hotspots.
* Areas that are over-engineered or under-engineered relative to my preferences.
* Existing ASCII diagrams in touched files — are they still accurate after this change?

Then load `references/interface-design.md` and work it for every new or modified public
interface: signature design (boolean traps, primitive obsession, union returns), the module's
error contract, making illegal states unrepresentable, boundary normalisation, depth over
breadth, and coupling hygiene (import cycles, layering violations, global mutable state,
temporal coupling). This is the section with the longest half-life — a bad signature outlives
every bug in the diff.

**STOP.** Per the global stop rule.

### 3. Test review
Make a diagram of all new UX, new data flow, new codepaths, and new branching if statements or outcomes. For each, note what is new about the features discussed in this branch and plan. Then, for each new item in the diagram, identify what test will be needed (unit, integration, or E2E) and flag any that lack a clear testing strategy. This is a planning exercise — the tests do not exist yet. The output feeds the Test Plan Artifact below; actual test writing happens during implementation via `/tdd-standards`.

For LLM/prompt changes: treat any edit to a prompt template, system prompt, tool/function definition, model ID or routing rule, retrieval or chunking config, or an LLM-judge rubric as eval-affecting (plus any additional patterns the project's own CLAUDE.md names). If this plan touches ANY of those, state which eval suites must be run, which cases should be added, and what baselines to compare against. Then use AskUserQuestion to confirm the eval scope with the user.

Then load `references/test-adequacy-rubric.md` and judge the proposed tests against it — the
per-change-type bar, the mutation question ("if the implementation were subtly wrong, which named
test fails?"), over-mocking signals, the flakiness source table, and what is worth more than
another unit test. Record the verdict table and apply the blocking/warning thresholds as written;
do not soften a blocking finding into a warning.

**STOP.** Per the global stop rule.

### Test Plan Artifact

After producing the test diagram, append a `## Test Plan` section to the active `todo/<n>-<slug>.md` task file. If no task file exists for this branch, add the section to `TODO.md` under the relevant task row.

Choose the shape by the change. A backend, job, manifest, or infrastructure change uses this
behaviour matrix:

```markdown
## Test Plan
Generated by /codebase-eng-review on {date}

| Behaviour / invariant | Trigger or failure | Expected result | Verification |
|---|---|---|---|
| {accepted outcome} | {input, event, or operating condition} | {observable result} | {test or check} |
```

A web UI change uses the page-based template:

```markdown
## Test Plan
Generated by /codebase-eng-review on {date}

### Affected Pages/Routes
- {URL path} — {what to test and why}

### Key Interactions to Verify
- {interaction description} on {page}

### Edge Cases
- {edge case} on {page}

### Critical Paths
- {end-to-end flow that must work}
```

Include only what helps a tester know **what to test and where** — not implementation details.

### 4. Performance review and optimisation opportunities

Load `references/performance-review.md` — the catalogue covers database/IO, algorithmic
complexity, memory, caching, concurrency, frontend/API efficiency, and a quick-win checklist.

**STOP.** Per the global stop rule, and offer "do nothing — not worth the complexity" as an option on every optimisation.

### 5. Resilience and idempotency

**Only run this section when the plan adds or modifies any of the following:** an outbound
network call, a queue or stream consumer, a webhook handler, a scheduled job, a retry, a
multi-step operation that is not a single transaction, or a mutation a client can submit twice.

**If none apply — state "no new delivery or failure surface" and move on.**

Otherwise load `references/resilience-review.md` and work it: idempotency ("is it safe to run
twice?"), timeouts and deadline budgets, retry policy and amplification, degradation and
bulkheads, partial-failure state, concurrency correctness, and rollout containment. Produce the
required output table — one row per new mutating or outbound codepath.

This section catches the largest class of production incidents the rest of the review cannot
see: code that is correct once and wrong on the retry.

**STOP.** Per the global stop rule. State the concrete failure, not the principle.

### 6. Observability

Load `references/observability-review.md` when changed runtime behaviour introduces or alters
failures that operators must detect or diagnose. Skip prose-only changes and unaffected telemetry,
and say which. Work it: the signal-per-codepath table, error context, correlation
across async boundaries, metric cardinality, the silent-failure hunt, and debuggability
affordances.

The bar is cognitive pattern #5 made concrete: a page fires at 03:00, the on-call has only logs,
metrics, and traces — can they localise the fault in ten minutes?

**STOP.** Per the global stop rule. For any silent failure with user-visible impact, recommend the
specific signal — which metric, which label, which alert.

### 7. Correctness classics

Load `references/correctness-classics.md` and work only the sections the change triggers: time
and clocks, numbers and money, ordering and pagination, text and encoding, collections and
absence, configuration and startup, resource lifecycle. State which sections you skipped.

These are cheap to check and are found in production rather than in review — a missing pagination
tiebreaker or a naive datetime produces no error, just wrong answers.

**STOP.** Batch independent findings into one AskUserQuestion call, each with `file:line` and the concrete wrong behaviour.

### 8. Upgrade & transition path

**Only run this section when the plan includes any of the following:**
- A schema or data model change affecting live data
- A breaking or backward-incompatible API, interface, or contract change
- Replacement or removal of a running service, component, or dependency
- A change to how consumers discover or connect to a service (endpoint, protocol, auth)
- A dependency upgrade with a compatibility break

**If none apply — state "No migration required — additive change" and move on.**

Otherwise load `references/migration-checklist.md` and work it: migration pattern, backward
compatibility, version skew, rollback cost, deprecation, traffic migration — then its **migration
mechanics** section, which covers the migration run itself: lock-taking vs online DDL, chunked
and resumable backfills, runtime estimated against production row counts, deploy-vs-migrate
ordering, and post-migration integrity verification. Strategy gaps cause arguments; mechanics
gaps cause outages.

**STOP.** Per the global stop rule.


## CRITICAL RULE — How to ask questions
Load `references/questioning-protocol.md` (in the `codebase-arch-review` skill directory) — it is the shared protocol for this skill, arch-review, and design-review. Additional rules for plan reviews:
* Describe the problem concretely, **with file and line references**.
* **Map the reasoning to my engineering preferences above** (§My engineering preferences). One sentence connecting your recommendation to a specific preference (DRY, explicit > clever, minimal diff, etc.).

## Required outputs

### "NOT in scope" section
Every plan review MUST produce a "NOT in scope" section listing work that was considered and explicitly deferred, with a one-line rationale for each item.

### "What already exists" section
List existing code/flows that already partially solve sub-problems in this plan, and whether the plan reuses them or unnecessarily rebuilds them.

### Backlog updates
Load `references/todo-capture.md` (in the `codebase-arch-review` skill directory) and follow it —
one grouped proposal for all TODOs, never skipped.

### Diagrams
The plan itself should use ASCII diagrams for any non-trivial data flow, state machine, or processing pipeline. Additionally, identify which files in the implementation should get inline ASCII diagram comments — particularly Models with complex state transitions, Services with multi-step pipelines, and Concerns with non-obvious mixin behavior.

### Failure modes
For each new codepath identified in the test review diagram, list one realistic way it could fail in production (timeout, nil reference, race condition, stale data, etc.) and whether:
1. A test covers that failure
2. Error handling exists for it
3. The user would see a clear error or a silent failure

If any failure mode has no test AND no error handling AND would be silent, flag it as a **critical gap**.

### Completion summary
At the end of the review, fill in and display this summary so the user can see all findings at a glance:
- Step 0: Scope Challenge — ___ (scope accepted as-is / scope reduced per recommendation)
- Architecture Review: ___ issues found
- Code Quality Review: ___ issues found
- Interfaces & Coupling: ___ issues found
- Test Review: diagram produced, ___ gaps identified
- Test Adequacy: ___ blocking, ___ warnings
- Performance Review: ___ issues found, ___ optimisation opportunities surfaced, cost delta ___
- Resilience & Idempotency: ___ (skipped — no new delivery surface / N gaps found)
- Observability: ___ gaps, ___ silent failures (___ alerted / ___ logged only / ___ no signal)
- Correctness Classics: ___ sections applicable, ___ findings
- Upgrade & Transition Path: ___ (skipped — additive change / N gaps found)
- NOT in scope: written
- What already exists: written
- Backlog updates: ___ items proposed to user
- Failure modes: ___ critical gaps flagged
- Lake Score: X/Y recommendations chose complete option (ratio of decisions where the more complete/thorough option was selected over a shortcut; higher = more engineering rigour applied)

## Retrospective learning
Check the git log for this branch. If there are prior commits suggesting a previous review cycle (e.g., review-driven refactors, reverted changes), note what was changed and whether the current plan touches the same areas. Be more aggressive reviewing areas that were previously problematic.

## Formatting rules
* NUMBER issues (1, 2, 3...) and LETTERS for options (A, B, C...).
* Label with NUMBER + LETTER (e.g., "3A", "3B").
* One sentence max per option. Pick in under 5 seconds.
* After each review section, pause and ask for feedback before moving on.

## Review Log

After producing the Completion Summary, print a brief review summary to the user:

```
Eng Review complete — unresolved decisions: N, critical gaps: N
Status: clean | issues_open  |  Mode: FULL_REVIEW | SCOPE_REDUCED
```

## Unresolved Decisions

If the user does not respond to an AskUserQuestion or interrupts to move on, note which decisions were left unresolved. At the end of the review, list these as:

**Unresolved decisions that may bite you later:**
- {issue N}: {one-line description of the deferred decision and its risk}

Never silently default to an option for an unresolved decision.