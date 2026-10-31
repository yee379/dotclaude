---
name: spike
description: Run a bounded, throwaway probe that answers one falsifiable question about viability — whether a library, API, query, manifest, or approach works here — before committing to a plan, then feed the verdict back into the task's scope. Use for "will this work", "is this feasible", "try it quickly", an unknown that blocks an acceptance criterion, or a `Spike needed:` line in a task file.
origin: local
---

# Spike

A spike answers one question by running something. It yields a verdict and a measured fact, never
production code. Its purpose is to reshape the task: every spike states why it is needed and what
each outcome would change, and every verdict is applied back to the task before work continues.

## When to run

Run when all four hold:

- An unknown changes the design, the scope, or an acceptance criterion.
- Reading cannot answer it. Docs, code, and prior ADRs come first: `/search-first`, `/research`.
- Trying costs less than discovering the answer after building.
- The verdicts lead to different tasks. If every verdict would leave the task as it is, or change
  it the same way, skip the spike.

Otherwise skip, and say nothing. Never spike to look thorough. Existence checks (a dependency, a
symbol, a CRD, a schema) belong to `draft-prd` Phase 2.5. A spike tests behaviour.

## Before the run

State these six in the task's `## Spike Log` as `Spike N`, or in the reply when no task exists.
Give the user items 1, 2, and 4 in the reply before the run, in two to four lines. A `Spike needed:`
line in Open Questions seeds item 1, and `/draft-prd` Phase 0 runs it.

1. **Why.** The decision or AC this blocks, and why reading cannot answer it. After the first
   spike, cite what the previous result left open.
2. **Question.** One falsifiable question. "Does X return 10k rows in under 200 ms on the dev DB?"
   not "Is X fast?" One question may test several candidates against the same threshold, one
   result row each. That counts as one spike.
3. **Pass threshold.** The number or observable that counts as viable, fixed before the run. Take
   it from the AC. With none, propose one and get the user's confirmation before the run.
4. **Impact.** For each verdict, what changes in this task and how: Goals, Non-Goals, requirements
   and ACs, Design, Implementation Plan slices, priority or effort, Risk Register, status. "Not
   viable" names the fallback or the scope cut, not only "rescope".
5. **Method.** The exact command or the smallest script that answers it, plus a control: a case
   known to pass, which shows the method can detect success.
6. **Limit.** A timebox, default 1 hour of work, and a stop point if setup alone exceeds it. For
   load or paid resources, a request-volume and cost cap. At most 3 spikes per task. A 4th goes to
   the user.

## Safety

- **Throwaway.** Work in a scratch directory, a worktree (`/git-worktree`), a dev namespace, or a
  disposable copy.
- **Environments.** Read-only calls may go to any environment you already have read access to.
  Writes go only to scratch space, a dev namespace, or a disposable copy. A write to any other
  live system needs the user's authorization for that specific action. A spike request does not
  authorize an apply, a push, or a deletion. Prod takes no writes and no load.
- **Load.** No load against a shared, rate-limited, or per-call-billed service without the user's
  authorization. Stay inside the cap from Limit.
- **Untrusted code.** Installing a package or running a downloaded script executes untrusted code.
  Use a disposable environment and pin the version. Read the install script when the package is
  unfamiliar.
- **No secrets** in output or notes.
- **Spike code never merges.** Production code written from a spike is rewritten under
  `/tdd-standards`. The pass threshold is the spike's only check.
- **Cleanup.** Remove what the spike created. List anything left.

## Run

Run the control first. A control that cannot pass ends the spike as inconclusive. Then run the
method. A deterministic question runs once. A measurement such as latency, throughput, or memory
repeats: record `n` and the spread, and judge the threshold on the worst run. Record real output,
numbers and error text, verbatim. A failure outside the question, such as auth or a missing tool,
is fixed inside the timebox or ends the spike as inconclusive.

| Verdict | Meaning | Next |
|---|---|---|
| viable | Met the threshold | Apply the Impact entry |
| viable with change | Met it after a stated change that the run included | Apply the Impact entry and record the change |
| not viable | Missed the threshold, with a passing control | Apply the Impact entry. The user decides the fallback. |
| inconclusive | Timebox expired, setup blocked it, or the control failed | Ask the user: extend, descope, or accept an unverified assumption |

Inconclusive is never a pass. A viable verdict holds only for the environment the spike ran in.

## Apply to the task

Do this before any further step, in order:

1. **Make the changes** that the Impact entry named for this verdict, and log each as before →
   after. Weakening an AC, dropping a Goal, or adding a Non-Goal needs the user's confirmation
   first. Adding or tightening a measured threshold does not.
2. **Re-check the rest.** Re-read the Problem Statement, Goals, Non-Goals, and ACs against the
   result. A result can invalidate more than the Impact entry predicted. Fix what it made stale.
3. **Re-size.** Reassess priority and effort. If the result makes the task larger than one task,
   `draft-prd`'s Phase 8 circuit-breaker applies: split it through `/prd-workflow` § Creating a
   task, with Provenance `spike N of #<task>`, and cross-link the new tasks as related.
4. **State the scope.** Write `Scope after`, the Goals and Non-Goals as they now stand, and tell the
   user that one line.
5. **Choose the next step.** Another spike needs its own Why that cites what this result left
   open, and counts toward the cap. Otherwise return to the caller.

## Record

Write the result where the task file already has a place for it:

- **Spike Log:** the primary record, one block per spike. Block format: the `prd-workflow` task
  templates, § Spike Log.
- **Measured facts:** one row with the fact, the value, the date, and in the last cell the exact
  command, where it ran, the versions, and what differs from the target.
- **Risk Register:** any gap between the spike environment and the target.
- **Design → Key Decisions:** only a design choice that the verdict sets.
- **Open Questions:** strike the resolved question and cite `Spike N`.
- **`todo/research/<slug>/spike-<n>.md`:** longer notes, only when the row cannot carry them.
- **Found during implementation:** log it as the next `Spike N`, and add a `### Problem:` entry in
  Problems & Solutions when the verdict changes the Implementation Plan.

With no task file, give the same record in the reply. Report in one line:
`Spike: <question>. Verdict: <verdict>. <fact>. Scope after: <line>.`
