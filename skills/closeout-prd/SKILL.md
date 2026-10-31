---
name: closeout-prd
description: Update affected documentation and task records against a shipped PR or commit range. Use for feature closeout, post-merge documentation, and requested documentation passes before merge.
license: MIT
---

# Feature Closeout

Reconcile documentation and task state against what actually shipped. Use after merge, or before
merge when the user explicitly requests a documentation pass. Determine that mode from evidence;
do not require an unmerged feature branch for post-merge closeout.

## 1. Identify the shipped change

Use the named PR, merge/squash commit, release, or explicit base/head range. If not provided,
inspect the task and history to find it. Ask only if multiple plausible changes remain. Record
both the comparison and whether the feature has merged. For a PR, inspect its recorded commits,
files, and final merged state rather than assuming a surviving feature branch.

- Unmerged work: compare the known merge base to the feature head.
- Squash merge: compare the squash commit's parent to that commit.
- Merge commit: compare the destination parent to the merge commit.
- Multiple shipped commits: use the verified before/after range.

A `base...HEAD` comparison after merge can be empty; do not mistake it for no shipped changes.
Read current files before updating them. Follow the repository's checkout policy; use a dedicated
follow-up branch/worktree when appropriate and preserve unrelated changes.

## 2. Build the documentation checklist

Start with any `doc-review` findings and the shipped diff. Identify changed behavior, interfaces,
configuration, commands, operational assumptions, and removed capabilities. Update only affected
documents, such as README, architecture/API docs, configuration examples, contributing guidance,
runbooks, ADRs, or CHANGELOG. Do not create every document merely to satisfy a list.

Check statements against current implementation. Keep examples and commands reproducible; mark
unavailable validation accurately. Explain the resulting behavior for a reader without session
context. Use the prose references in `agentic-standards` when applicable. A rewrite's line count
alone is not a reason to stop; preserve meaning and stay within the requested documentation scope.

## 3. Reconcile task state

Use `prd-workflow` to update the task and `TODO.md`. Record actual verification and unresolved
limitations. Do not label code shipped, deployed, or applied without corresponding evidence.
Capture real Problems & Solutions entries; state none when no such problems occurred.

Route accepted follow-ups into the existing backlog with provenance and actionable context.
Do not expand this closeout into implementing unrelated improvements. Keep deployment logs and
review history accessible rather than replacing them with a final summary.

## 4. Version and release metadata when applicable

Follow the repository's version policy and existing session decision. Derive the shipped version
from history; do not attribute an older task to the newest version simply because it is current.
Use `(no release)` for unversioned work when the task schema calls for it.

Bump a version only when requested or required by an applicable established policy. Reuse an
already agreed version; ask only for a consequential choice the policy/session does not settle.
Creating or pushing tags, publishing, and deploying require scope beyond ordinary doc updates.
Never imply those happened because VERSION changed.

## 5. Verify and finish

Inspect the diff for factual accuracy, broken links, obsolete commands, accidental scope changes,
and task/index consistency. Run relevant documentation checks and applicable example checks.
Report skipped or unavailable validation without claiming success.

If no changes are needed, report that directly. Otherwise commit named task files when in scope.
For post-merge work, leave a follow-up commit/PR according to repository policy; pushing a closed
feature branch does not update the merged feature. Do not automatically push, update external PR
bodies, merge, tag, or release without authorization for that action.

Report what changed, where it is recorded, validation, and any remaining action. Keep the source
PR/commit range in the task so a later contributor can reconstruct the closeout.
