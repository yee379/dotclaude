#!/usr/bin/env bash
# handoff-check.sh — compare a task file's `## Handoff` against the repository.
#
# Usage: handoff-check.sh <task-file>
#
# Reads the commit SHA from the `**As of:**` line under `## Handoff`, then lists the
# commits since that SHA that touched anything other than the task file itself (the
# commit that updates the handoff must not make it look stale), and the uncommitted
# paths. Works from any directory: git runs in the task file's repository.
#
# Exit 0: the handoff is current.
# Exit 1: it is stale, missing, has no valid As-of SHA, or As-of is not an ancestor of HEAD.

set -euo pipefail

TASK_FILE="${1:?usage: handoff-check.sh <task-file>}"
[ -f "$TASK_FILE" ] || { echo "NO FILE  $TASK_FILE"; exit 1; }

if ! grep -q '^## Handoff' "$TASK_FILE"; then
  echo "NO HANDOFF  $TASK_FILE has no '## Handoff' section"
  exit 1
fi

# The first `**As of:**` line between `## Handoff` and the next `## ` heading.
as_of_line=$(awk '/^## Handoff/{f=1; next} f && /^## /{exit} f && /^\*\*As of:\*\*/{print; exit}' "$TASK_FILE")
sha=$(printf '%s\n' "$as_of_line" | sed -n 's/.*`\([0-9a-f]\{7,40\}\)`.*/\1/p')
if [ -z "$sha" ]; then
  echo "NO AS-OF  '**As of:**' holds no commit SHA in backticks"
  exit 1
fi

abs=$(realpath -- "$TASK_FILE")
top=$(git -C "$(dirname -- "$abs")" rev-parse --show-toplevel)
rel=${abs#"$top"/}
g() { git -C "$top" "$@"; }

if ! g cat-file -e "${sha}^{commit}" 2>/dev/null; then
  echo "UNKNOWN SHA  $sha is not a commit in this repository"
  exit 1
fi
if ! g merge-base --is-ancestor "$sha" HEAD; then
  echo "DIVERGED  $sha is not an ancestor of HEAD (rebase, or another branch)"
  exit 1
fi

pathspec=(-- . ":(exclude,literal)$rel")
n=$(g rev-list --count "${sha}..HEAD" "${pathspec[@]}")
dirty=$(g status --short)

echo "task:   $rel"
echo "as of:  $sha   head: $(g rev-parse --short HEAD)   branch: $(g rev-parse --abbrev-ref HEAD)"

if [ -n "$dirty" ]; then
  echo "UNCOMMITTED  $(printf '%s\n' "$dirty" | wc -l) path(s) — 'Where things stand' should name them"
  printf '%s\n' "$dirty" | head -20 | sed 's/^/  /'
fi

if [ "$n" -eq 0 ]; then
  echo "CURRENT  no commits since As-of"
  exit 0
fi

echo "STALE  $n commit(s) since As-of — update the handoff"
g log --oneline "${sha}..HEAD" "${pathspec[@]}" | head -30 | sed 's/^/  /'
exit 1
