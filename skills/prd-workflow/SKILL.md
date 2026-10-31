---
name: prd-workflow
description: Track tasks and backlog state in todo/ and TODO.md; create, select, resume, implement, and close work. Open tasks may proceed directly to implementation unless a review gate is explicitly required.
---

# Task Workflow

Track work in `todo/<number>-<slug>.md` with `TODO.md` as the priority index. Preserve an existing
repository convention when it differs. The task file owns detailed requirements, provenance,
decisions, and evidence; the index summarizes it. Update both when status or priority changes.
Do not create a competing `TODOS.md` backlog.

## Task schema

Use the matching template for a new task, retaining only sections relevant to the work:

- [references/codebase-task-template.md](references/codebase-task-template.md)
- [references/platform-task-template.md](references/platform-task-template.md)
- [references/priority-status-key.md](references/priority-status-key.md): labels and release attribution.

Record title/number, priority, status, branch/PR when present, problem, goals, acceptance criteria,
implementation/verification plan, and provenance. Give links a reason (dependency, source finding,
or affected task). Allocate the next number against the current tree; do not reserve guessed
identifiers in a long-lived plan. Keep existing index columns and ordering.

## Status transitions

This table owns the start/review policy; the status key defines the labels.

| From | To | Condition |
|---|---|---|
| Preparing | Open | The task is sufficiently described to select or plan. |
| Open | In Progress | Implementation is requested and requirements are sufficient; board review is optional unless explicitly required. |
| Open | In Review | Board review is requested or required. |
| In Review | Reviewed | The review clears the plan, with any warnings recorded. |
| In Review | Open | Review is blocked or unstable; record unresolved issues and any applicable gate. |
| Reviewed | In Progress | Implementation is requested; check that the reviewed assumptions still hold. |
| In Progress | Implementation Done | Accepted behavior implemented and relevant checks completed. |
| Implementation Done | Code Review | A code review is requested or required by project policy. |
| Code Review | Implementation Done | Review finds unresolved defects; fix and re-review affected behavior. |
| Implementation Done / Code Review | PR Open | Applicable checks/reviews pass and a PR is opened. |
| PR Open | Merged | Merge is confirmed. |
| Merged | Complete | Documentation and task closeout are complete. |
| Merged / Complete | Deployed / Applied | The release or apply actually succeeded and was verified. |
| Any active state | Won't Do | Cancellation is explicit and its reason is recorded. |

**Open → In Progress is a supported path.** Do not insert a review or permission question merely
because a task has not been Reviewed. A recorded unresolved defect still needs resolution; a
required gate cannot be bypassed by changing the status label. Implementing infrastructure does
not itself authorize applying it to a cluster. Status records evidence, not intention.

## Create or select work

For a tracking-only request, create the task and index row without starting implementation.
If the user also requested implementation, continue within that scope; do not stop after filing.

If a task number is named, open its matching file directly. Otherwise inspect `TODO.md`, choose
by priority/dependencies, and read the selected task. Inspect the code/manifests before treating
an old plan as current. Fill routine gaps from evidence. Ask only for missing constraints or
material decisions, continuing independent work while awaiting answers.

For a sparse task, use `draft-prd` when substantial design is needed; a small task can be clarified
inline. Once implementation starts, record In Progress and the actual branch. Use `git-worktree`
when isolation is needed; do not force every task to branch from a hardcoded `main`.

## During implementation

Keep checklists current and record decisions that change the plan. Capture actual problems with
root cause, solution, and remaining limits; if none arose, say so rather than inventing entries.
List adjacent findings separately and route accepted follow-ups through this same task schema.
Do not expand the implementation solely to clear neighboring backlog items.

Use the project's test/review conventions. Stage named files belonging to this task. Inspect the
staged diff before committing; preserve unrelated user changes. Report any failed or unavailable
checks accurately. Commit cadence follows the repository and session instructions.

## PRs, closeout, and deployment

Before opening a PR, ensure applicable checks pass and resolve review blockers. Describe the
concrete behavior change and validation. Creating a PR does not imply permission to merge it.

After merge, use `closeout-prd` with the PR or shipped commit range. Record the actual shipped
release, or `(no release)` where appropriate, using evidence from history. Do not invent a version
or require a bump for an unversioned change.

A deployment/apply log records target, command, revision/release, outcome, checks, and rollback if
one occurred. Use the relevant deployment/release workflow only within authorized scope. Mark
Deployed/Applied after observing success, not merely after merging manifests.

## Status report

Give the current state, what is complete, failed/unavailable checks, and the next concrete action.
Keep detailed evidence in the task and link it instead of copying the entire history into chat.
