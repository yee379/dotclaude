---
name: git-worktree
description: Isolate independent implementation streams in Git worktrees while preserving existing work and the intended base branch. Use for substantial changes, parallel writers, or requested worktree cleanup.
metadata:
  origin: local
---

# Git Worktree Workflow

Isolate independent implementation streams without disturbing existing work. Use a worktree for
parallel writers, substantial changes, or a dirty checkout that must remain available. A small
edit may stay in the current checkout when that fits the user's workflow. A worktree is not a
requirement to change the user's chosen base branch or to merge automatically.

## Inspect and choose a base

Read `git status --short`, the current branch, existing worktrees, and repository instructions.
Preserve unrelated changes. Choose the user-requested base first; when extending an existing
feature, its current branch may be the correct base. Otherwise resolve the repository's default
branch, for example from `refs/remotes/origin/HEAD`. Do not assume `main` or that a remote exists.
Fetch only when remote freshness is needed and network access is authorized. Record the chosen
base and revision. A worktree made from HEAD includes commits, not uncommitted changes.

## Create isolation

Use the host's worktree capability if available and its constraints fit the task. Otherwise use
portable git with a unique branch/path, outside an existing worktree where appropriate:

```sh
git worktree add -b <task-branch> <worktree-path> <base-ref>
```

Pass the worktree path to any authorized writer. Separate independent writers into different
worktrees; reviewers that return findings need only read access. Use the command tool's working
directory or `git -C <path>` rather than relying on a persistent shell directory change.

## Work and verify

Inspect the worktree before editing. Change only task files, run relevant checks, and review the
diff. Commit coherent units when requested or consistent with repository policy. Report whether
changes are committed; do not define successful implementation solely by commit existence.
Keep completed work recoverable even if integration is deferred.

## Integrate when in scope

Follow the project's PR/merge process. A request to implement does not automatically authorize
merging, pushing, deploying, or deleting a branch. When local integration is needed to install the
requested result and authorized, inspect the destination checkout first and preserve its changes.

```sh
git -C <destination> merge --ff-only <task-branch>
```

If histories diverge, inspect the difference. Rebase only this task's unpublished commits when
appropriate; otherwise preserve history and report the conflict. Never reset another checkout or
force-push to make integration succeed. Re-run affected checks after resolving conflicts.

## Cleanup

Remove a worktree only when cleanup is requested or included in the authorized workflow and its
work is preserved. Inspect dirty/untracked files and confirm integration into the intended base.
Use `git worktree remove <path>` without force; use `git branch -d <branch>` only after checking
that its work is preserved. Refusal is a reason to inspect, not to add force. Squash merges may
need explicit content verification because ancestry alone will not establish preservation.

Keep unfinished worktrees and report their paths. Report unrelated stale worktrees without
removing them. Host-specific exit/remove tools may also delete branches; inspect their actual
behavior before using them. Do not assume Claude-only tool names exist on another host.
