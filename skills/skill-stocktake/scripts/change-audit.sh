#!/usr/bin/env bash
# change-audit.sh — flag skill files that shrank or lost rules since the last stocktake
# Usage: change-audit.sh RESULTS_JSON [SKILLS_DIR]
# Output: one line per flagged file, then the removed rule lines; nothing when clean.
#
# Compares the working tree against .evaluated_commit in RESULTS_JSON. A .md file is
# flagged "SHRUNK" when it lost SHRINK_THRESHOLD percent (default 30) or more of its lines.
# Removed lines that state a rule (mandatory, must, never, blocks, gate, do not, or a
# numeric threshold) are listed for every changed file, shrunk or not.
#
# The exit status is always 0: findings are input for the stocktake, not a gate.

set -euo pipefail

RESULTS_JSON="${1:-}"
SKILLS_DIR="${2:-$HOME/.claude/skills}"
THRESHOLD="${SHRINK_THRESHOLD:-30}"

if [[ -z "$RESULTS_JSON" || ! -f "$RESULTS_JSON" ]]; then
  echo "Error: RESULTS_JSON not found: ${RESULTS_JSON:-<empty>}" >&2
  exit 1
fi

sha=$(jq -r '.evaluated_commit // empty' "$RESULTS_JSON")
if [[ -z "$sha" ]]; then
  echo "No evaluated_commit in $RESULTS_JSON; the next save-results.sh run records one." >&2
  exit 0
fi

if ! git -C "$SKILLS_DIR" cat-file -e "${sha}^{commit}" 2>/dev/null; then
  echo "evaluated_commit $sha is not in this repository; skipping the change audit." >&2
  exit 0
fi

git -C "$SKILLS_DIR" diff --relative --numstat "$sha" -- . |
  while IFS=$'\t' read -r added deleted path; do
    [[ "$added" == "-" ]] && continue
    [[ "$path" == *.md ]] || continue
    old=$({ git -C "$SKILLS_DIR" show "$sha:./$path" 2>/dev/null || true; } | wc -l)
    [[ "$old" -gt 0 ]] || continue

    net=$((deleted - added))
    if [[ "$net" -gt 0 ]] && (( net * 100 / old >= THRESHOLD )); then
      echo "SHRUNK $((net * 100 / old))%: $path ($old -> $((old - net)) lines)"
    fi

    removed=$(git -C "$SKILLS_DIR" diff --relative -U0 "$sha" -- "$path" |
      grep -E '^-[^-]' |
      grep -iE 'mandatory|must|never|blocks?|gate|do not|[0-9]+ ?(%|rounds|lines|commits|files)' |
      head -20 || true)
    if [[ -n "$removed" ]]; then
      echo "RULES REMOVED: $path"
      echo "$removed" | sed 's/^/  /'
    fi
  done
