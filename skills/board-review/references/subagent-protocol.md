# Subagent Protocol — Reviewers Running Inside /board-review

Shared by `codebase-arch-review`, `codebase-eng-review`, `codebase-ux-review`, `doc-review`,
`security-review`, and `standards-review`. The orchestrator provides two paths:

- `Plan file:` — path to read from disk
- `Output file:` — path to write findings to (e.g. `todo/review/<slug>/round-N-<xx>.md`)

**If an output file path was provided, follow this protocol exactly.**

**Do not edit the plan, the task file, or any ADR.** Propose every change under `## Amendments`.
The orchestrator is the single writer and applies them one at a time, so parallel reviewers cannot
overwrite each other. This overrides any instruction in the loading skill to edit the plan, append
a Test Plan, or write an ADR to disk.

**Register.** The findings file is an artifact other people read, so write it in normal prose:
full sentences, articles intact, quoted evidence verbatim. Compressed chat style does not apply
here. Keep it tight — no preamble, no narration, no restating the plan back — but do not drop
articles or write fragments. Prose quality rules are in
`~/.claude/skills/agentic-standards/references/no-ai-slop.md`, and the voice, tense, and
evidence-marking rules for a findings file are in the same directory's `technical-prose.md`.

## 1. Write the skeleton first

Before any analysis, create the output file:

```
## Summary
_(written last)_

## Issues
_(in progress)_

## Opportunities
_(in progress)_

## Decisions Required
_(in progress)_

## Amendments
_(in progress)_

## Status
IN PROGRESS
```

**Exactly one `## Status` heading may exist in the file.** Edit the skeleton's heading in place at
the end. Never append a second `## Status` block at a checkpoint: it leaves a stale `IN PROGRESS`
line below the real verdict. `status-of.sh` reads the first heading, so the verdict stays right, and
both scripts flag the duplicate, but the Early signal column then contradicts its own status symbol.

## 2. Write after every checkpoint

Each skill names its own checkpoints (its review sections or scored dimensions). After each one:

- Append new issues/findings to `## Issues`, one line each: `<severity> | <area> | <description>`,
  for example `blocking | auth | JWT expiry not validated on refresh endpoint`
- Append non-defect ideas — feasibility doubts, simpler/cheaper alternatives, things worth doing
  but not required to ship — to `## Opportunities`. These do not count toward the `design:`/
  `precision:` ratio and do not drive round iteration; they are carried into the task file's
  follow-ups by the orchestrator after the review completes.
- Append any new `### Decision:` entries to `## Decisions Required`
- Append any proposed plan amendments, each tagged per §2a, with the location, the current text,
  and the replacement text on indented lines
- Do NOT wait until the end — write each checkpoint's findings immediately

## 2a. Tag every amendment `design:` or `precision:`

Each line in `## Amendments` carries exactly one prefix:

- `design:` — the plan as written would produce wrong, unsafe, or unbuildable behaviour. Fixing it
  changes what gets built.
- `precision:` — the plan disagrees with itself or with the repo: stale citation, duplicated value,
  a rule restated inconsistently, an over-scoped claim, a row in the wrong delivery slice. Fixing it
  changes only the text.

End the section with `TOTAL: N design, M precision`.

The orchestrator decides whether to spend another round based on the `design:` count alone, so the
tag must be honest both ways: a design defect tagged `precision:` ships a real bug; a precision fix
tagged `design:` forces a needless round.

**Precision ceiling.** Past ~10 precision amendments, stop proposing and collapse the remainder into a
single `## Issues` line — "N further precision defects of the same class" — with the list beneath it.
An undifferentiated wall of cosmetic edits is indistinguishable from instability, and it gets plans
blocked that nobody found fault with.

## 3. Suppress AskUserQuestion

Do not call AskUserQuestion. For every decision point, write a structured `### Decision:` entry
in `## Decisions Required` and continue with the best safe default, documenting the assumption
explicitly. Use this format exactly. `consolidate-round.sh` counts blocking decisions by matching
`Severity.*blocking`, so a reworded `**Severity:**` line is not counted.

```
### Decision: <short title>
- **Severity:** blocking | judgement-call | defaulted
- **Question:** The exact question the user needs to answer.
- **Options:** A) ... B) ...
- **Assumed:** Which option you proceeded with and why.
- **Impact if wrong:** What changes if the user picks differently.
```

- `blocking` — cannot proceed safely; write FAIL and stop. The main session must get a human answer.
- `judgement-call` — a reasonable default was taken; the user should consciously accept it.
- `defaulted` — an obvious, safe default; flagged for transparency only.

## 4. Write ## Summary and final ## Status last

Replace the `_(written last)_` placeholder only after all checkpoints are complete. `## Summary`
is 3 to 5 bullets: the most important findings. Set
`## Status` to `PASS` | `PASS WITH WARNINGS` | `FAIL` — unless the skill defines its own
scoring thresholds, which take precedence.
