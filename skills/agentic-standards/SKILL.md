---
name: agentic-standards
description: Standards for agentic engineering — eval-first execution, task decomposition, cost-aware model routing, and slop-free writing in agent-authored PRs, ADRs, docs, and review comments. Edits or audits drafts on request.
origin: ECC
---

# Agentic Standards

Use this skill for workflows where AI agents perform most implementation work and humans enforce quality and risk controls.

## Operating Principles

1. Define completion criteria before execution.
2. Decompose work into agent-sized units.
3. Route model tiers by task complexity.
4. Measure with evals and regression checks.

## Eval-First Loop

1. Define capability eval and regression eval.
2. Run baseline and capture failure signatures.
3. Execute implementation.
4. Re-run evals and compare deltas.

## Task Decomposition

Apply the 15-minute unit rule. Each unit:
- is independently verifiable
- has a single dominant risk
- exposes a clear done condition

## Model Routing

See `/multi-agent-handbook` Section 1 for the full model routing matrix. Summary:
- haiku: classification, boilerplate transforms, narrow edits, git operations
- sonnet: implementation and refactors, default model, everything else
- opus: architecture, root-cause analysis, troubleshoot, multi-file invariants, research, reviews, planning
- Exception: `board-review`'s platform board runs capacity, ops, eng, and doc reviewers at sonnet.
  See `board-review/references/platform-board.md`.

## Session Strategy

- Continue session for closely-coupled units.
- Start fresh session after major phase transitions.
- Compact after milestone completion, not during active debugging.

## Work Isolation & Commit Discipline

- One worktree per work stream, each on its own new branch. Never mix unrelated tasks, parallel
  agents, or independent features in the same working tree or branch — `git worktree add -b
  <branch> <path>` a fresh worktree+branch per unit of work. A branch can't be checked out in two
  worktrees at once, so this also stops parallel agents from colliding on the same branch.
- Commit every major procedure as it completes: each eval-first loop, each task-decomposition
  unit, each phase transition. Uncommitted work does not count as done.
- Commit messages: ultra terse. One line, imperative, conventional-commit type prefix (`feat:`,
  `fix:`, `docs:`, `refactor:`, ...), subject only — no body, no restating the diff, no filler.
  Reserve a body only for an irreversible or high-risk change that needs a rollback note.
- Open a pull request only for a block of related changes that reaches an end goal: a todo
  finished, a feature complete, a rollout step applied with its records. Each PR costs the user a
  review and a merge, so never open one for a small doc or progress update — a status line, a
  "step N applied" note, a one-file record. Put those on the branch of the work they describe, or
  hold them for the next PR that closes related work. Push branches as work completes; run
  `gh pr create` only when the block is ready. When unsure whether a change deserves its own PR,
  batch it.

### Stacked pull requests

Stack the PRs when one block of work is too large to review as one PR, but splits into layers that
each make sense alone. Examples: a release, then the pin that deploys it; a rename, then each
environment's cut-over. Each layer is a PR whose base is the branch below it, so its diff shows only
its own layer. A stack does not license small PRs: every layer must still pass the PR rule above.

**Build the stack**
- Branch each layer from the one below, and name the branches in order, for example
  `feat/<task>-1-<what>`, `feat/<task>-2-<what>`. One worktree per stack is enough; `git switch`
  between its layers. Two worktrees cannot hold the same branch.
- Open the bottom PR against the default branch, and each later one against the layer below:
  `gh pr create --base feat/<task>-1-<what> --head feat/<task>-2-<what>`.
- Put the stack in every PR body, bottom first, with this PR marked:
  `Stack: #101 → **#102 (this)** → #103. Merge in order; review this PR's diff only.`
- Keep a stack to three or four layers. A longer one usually means the plan needs re-splitting.

**Check CI before relying on it**
- Read the workflows' `on.pull_request.branches`. A filter such as `branches: [main]` skips every PR
  whose base is another layer, so its checks never run until it is retargeted.
- Required status checks and rulesets usually apply to the default branch only. A layer that targets
  another layer can therefore look mergeable with nothing checked. Run the checks on each layer
  before calling it ready.

**Change a lower layer**
- Commit the fix on the lower branch, push it, then bring it up through each higher layer by
  merging: `git switch <upper> && git merge <lower> && git push`. A merge needs no force-push.
- Rebase only if the repository requires linear history. Then rebase each layer onto the one below,
  bottom up, and push with `--force-with-lease`, never `--force`.

**Merge the stack**
- Merge bottom up, one layer at a time, each with `gh pr merge <n> --match-head-commit <sha>` once
  its checks pass on the commit being merged.
- After a layer merges, retarget the next one to the default branch:
  `gh pr edit <next> --base <default>`. GitHub retargets it by itself only when the merged layer's
  branch is deleted (`delete_branch_on_merge`, or `gh pr merge --delete-branch`).
- With merge commits, the retargeted layer's diff shrinks to its own commits, and no rebase is
  needed. With squash merges, the lower layer's commits are rewritten, so rebase the next layer
  first: `git rebase --onto <default> <old lower tip> <next>`, then push `--force-with-lease`.
- Never merge a higher layer into a lower one, or into a lower layer's branch, to skip ahead. That
  lands the upper layer's changes unreviewed under the lower PR.

## Review Focus for AI-Generated Code

Prioritize:
- invariants and edge cases
- error boundaries
- security and auth assumptions
- hidden coupling and rollout risk

Do not spend review cycles on style-only disagreements when format and lint already enforce style.

## Cost Discipline

Track per task:
- model
- token estimate
- retries
- wall-clock time
- success/failure

Escalate model tier only when lower tier fails with a clear reasoning gap.

## Writing Standards for Agent-Authored Prose

Agents generate most of the prose in a repo: PR and commit descriptions, ADRs, design docs,
review comments, runbooks, incident write-ups, status summaries. Nobody edits it, so slop
accumulates where it is hardest to remove later.

These rules cover everything persisted outside chat: code comments, PR and MR descriptions, docs,
ADRs, issue and defect bodies, memory entries, and messages to third parties. Other people read
these without your session context. Write them in full, ordinary English with articles and
complete sentences. Chat compression, such as the `Terse` output style, does not apply. Commit
messages are the one exception; they follow § Work Isolation & Commit Discipline.

Write them tight on the first pass. Three `tighten-docs` sections apply at authoring time, not only
when tightening an existing file: "Tighten the unit, not only the word", "A number is content or it
is decoration", and "State the finding, not the trail to it". Its fragment and imperative rules do
not apply. Those suit instruction files; an explanatory document keeps its articles, conjunctions,
and complete sentences.

Treat writing like code: it gets an eval. Before shipping prose others will read, run the
checklist in `references/no-ai-slop-eval.md`. If a check fails, fix it and run again.

The highest-value rules, applied to your own output:

1. Be concrete. "Cut deploy time from 40 minutes to 4" beats "improved efficiency."
2. Apply the portability test. A sentence that could move unchanged to another project is filler.
3. Show instead of labelling. Don't call a point important, surprising, or subtle. Demonstrate it.
4. Name sources. Replace "studies show" and "widely regarded as" with a citation or cut the claim.
5. End on the last concrete point. No summary recaps, no fake-profound kickers.
6. Let format follow content. No emoji headings, decorative bold, or headers over two sentences.

Never invent claims, numbers, or citations to satisfy a rule. If a fact is missing, ask.

Load `references/no-ai-slop.md` in full when:
- editing a draft the user supplies
- auditing a draft for slop without rewriting it (detect mode)
- writing a document long enough that the six rules above are not enough

Load `references/technical-prose.md` when generating a document that persists in the repo: an
ADR, PRD, todo task file, research report, runbook, incident write-up, review findings file, or
README section. The six rules and `no-ai-slop.md` both assume a human draft with a voice to
preserve; a document generated from scratch has neither, and needs the tense, evidence-marking,
and session-leakage rules that file supplies.

## Reference material

| Topic | File |
|---|---|
| Editing principles, banned words, slop patterns, edit/detect/self-check workflow | `references/no-ai-slop.md` |
| Pass/fail checklist to run after any rewrite | `references/no-ai-slop-eval.md` |
| Generative voice for persisted technical documents: reader model, tense, evidence marking, format choice | `references/technical-prose.md` |

## Architecture for Agent-Friendly Systems

Prefer agent-friendly architectures:
- explicit boundaries
- stable contracts
- typed interfaces
- deterministic tests

Avoid implicit behavior spread across hidden conventions.

