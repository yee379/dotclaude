# Shared vocabulary

Terms that several skills must spell the same way. `scripts/audit-refs.py` flags the retired
spellings in the last section. Changing this list is a policy change: it needs the user's approval.

## Task statuses

📋 Preparing · ⬜ Open · 🔎 In Review · 🔍 Reviewed · 🔄 In Progress · 🏁 Implementation Done ·
🧪 Code Review · 👀 PR Open · ✅ Merged · ✅ Complete · 🚀 Deployed (codebase) or 🚀 Applied
(platform) · ❌ Won't Do. Source: `prd-workflow/references/priority-status-key.md`.

## Verdicts and severities

| Skill | Tokens |
|---|---|
| `board-review` verdict | CLEAR TO BUILD, CLEAR TO APPLY, CLEAR WITH WARNINGS, BLOCKED, UNSTABLE |
| Board member status | PASS, PASS WITH WARNINGS, FAIL, IN PROGRESS |
| `code-review` | verdict CLEAR or BLOCKED; findings CRITICAL, WARNING, INFO |
| `security-review` | severity blocking, high, medium, low |

## Files and conventions

- Backlog: the `TODO.md` index plus `todo/<n>-<slug>.md` task files.
- Model tiers: `haiku`, `sonnet`, `opus`. The platform board runs `codebase-arch-review` (platform
  mode) and `platform-security-review` at opus and the other four reviewers at sonnet.
- Diff base: a `<base>` resolved per `git-worktree` § Base branch, never a fixed `main` or `HEAD~N`.

## Retired spellings

One rule per line: `pattern ==> replacement ==> allow` (the optional last field is a regex; a line
that matches it is not flagged, so the rule text itself can name the retired spelling).

```retired
👀 In Review ==> 🔎 In Review for plan review, 👀 PR Open once a PR exists
✅ Done\b ==> ✅ Complete
✅ Shipped ==> ✅ Complete
\bTODOS\.md\b ==> TODO.md and todo/ ==> [Nn]ever create|[Dd]o not introduce|no `TODOS|not .?`?TODOS
`/ship` ==> not an installed skill
/setup-browser-cookies ==> not an installed skill
/design-consultation ==> not an installed skill
\|\| echo "?HEAD~[0-9]+ ==> a resolved <base> per git-worktree § Base branch
merge-base HEAD (main|master) ==> merge-base HEAD <base>
```
