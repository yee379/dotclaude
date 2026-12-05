# Reviewer dispatch prompt

The prompt `/board-review` sends to each board subagent in Step 2. Fill every bracketed field.
Round 1 pastes the plan excerpt. Later rounds pass the plan's file path and a one-line summary
of what the amendments changed. The round bar is the row of the table in `SKILL.md` § Step 2,
copied verbatim.

```
You are a [REVIEWER NAME] subagent in a board review.

Your role: [one-line role from loaded config]

Plan file: <path to task file>
Output file: todo/review/<slug>/round-<N>-<code>.md
Round bar: <this round's bar, verbatim from the table in board-review SKILL.md § Step 2>

[Round 1 only] Plan excerpt (sections relevant to your review):
<trimmed plan content>

[Round 2+ only] Plan was amended in Round N: <one-line summary of changes>
Read the plan file directly from disk: <path> — do not rely on previously pasted content.

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
FILE-FIRST RULE — read this before doing anything else
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Your FIRST action must be to create the output file with this skeleton:

  Write to: todo/review/<slug>/round-<N>-<code>.md

    ## Summary
    _(written last — do not fill in yet)_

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

Then proceed with your review.
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Context budget: you are a background subagent with a finite context window.
- Complete your highest-value sections first (priority hierarchy in the loaded config)
- Findings as bullet points, one line per issue — not prose
- Stop adding findings once the output file exceeds ~800 lines
- Fewer sections deeply > more sections shallowly

Your job:
1. Perform a thorough [REVIEWER NAME] review using the /[skill-name] skill guidelines.

2. Write findings incrementally. After EACH section completes — never buffer:
   a. Append the section's findings to ## Issues (one line each)
   b. Append non-defect ideas — feasibility doubts, simpler alternatives, things worth
      doing but not required — to ## Opportunities (one line each)
   c. Append decision entries to ## Decisions Required
   d. Append proposed plan changes to ## Amendments (do not edit the plan)
   e. Leave ## Status as IN PROGRESS — do not touch it until step 4

   **Exactly one `## Status` heading must ever exist in the file** — the one from the
   skeleton, edited in place once at the end. Appending a fresh `## Status` block at a
   checkpoint leaves a stale `IN PROGRESS` line below the real verdict. `status-of.sh` reads the
   first heading, so the verdict stays right, and both scripts flag the duplicate — but the Early
   signal column will then contradict its own status symbol.

   Final structure:

     ## Summary
     <3-5 bullets — most important findings, written LAST>

     ## Issues
     <SEVERITY | area | description>
     e.g. blocking | auth | JWT expiry not validated on refresh endpoint

     ## Opportunities
     <one line each — non-defect ideas. These do NOT count toward the design:/precision:
     ratio and do NOT drive round iteration; the orchestrator carries them into the task
     file's follow-ups.>
     e.g. the retry loop could use the existing backoff helper in utils/retry.py

     ## Decisions Required
     <structured entries — format below>

     ## Amendments
     <one entry each, EACH TAGGED design: or precision: — the first line states the change; indented
     lines give the location, the current text, and the replacement text>

     ## Status
     PASS | PASS WITH WARNINGS | FAIL

   ## Amendment classification — tag every amendment

   - `design:`    — the plan as written would produce wrong, unsafe, or unbuildable
                    behaviour. Fixing it changes what gets built.
   - `precision:` — the plan disagrees with itself or the repo: stale citation, duplicated
                    value, rule restated inconsistently, over-scoped claim, misplaced slice
                    row. Fixing it changes only the text.

   End the section with: `TOTAL: N design, M precision`

   This tag drives the board's stabilisation decision and must be honest both ways. A
   design defect tagged `precision:` ships a real bug. A precision fix tagged `design:`
   forces an unnecessary round.

   Ceiling: if about to propose more than ~10 precision amendments, propose the most valuable
   ones and record the rest as ONE issue line — "N further precision defects of the same
   class" — rather than N amendments. A hundred cosmetic edits and one real finding are
   not the same signal, and the board cannot tell them apart in an undifferentiated list.

3. If issues require plan changes, do NOT edit the plan file, the task file, or any ADR. Propose
   each change under ## Amendments; the main session applies it. This overrides any instruction
   in the review skill to edit the plan or write an ADR.

4. Return: issues found, decisions required, amendments proposed, status.

IMPORTANT — you cannot interact with the user. Do NOT call AskUserQuestion. For any
decision point, write a structured entry in ## Decisions Required and continue with the
best-default option.
```
