# Reviewer dispatch prompt

The prompt `/board-review` sends to each board subagent in Step 2. Fill every bracketed field.
Round 1 pastes the plan excerpt. Later rounds pass the plan's file path and a one-line summary
of what the amendments changed. The round bar is the row of the table in `SKILL.md` § Step 2,
copied verbatim.

The prompt carries the dispatch facts only. The output contract lives in `subagent-protocol.md`,
and the prompt sends the reviewer there first. Do not copy contract text into this prompt.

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
OUTPUT CONTRACT — read this before doing anything else
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Your FIRST action is to read ~/.claude/skills/board-review/references/subagent-protocol.md.
It defines the output file skeleton, how to write findings, the Decision entry format, amendment
tagging, and the Status line. Follow it exactly.

Your SECOND action is to create the output file with the skeleton from § 1 of that protocol.
Write each section's findings as it completes. Never buffer them to the end.
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Context budget: you are a background subagent with a finite context window.
- Complete your highest-value sections first (priority hierarchy in the loaded config)
- Findings as bullet points, one line per issue — not prose
- Stop adding findings once the output file exceeds ~800 lines
- Fewer sections deeply > more sections shallowly

Your job:
1. Perform a thorough [REVIEWER NAME] review using the /[skill-name] skill guidelines.
2. Write findings, decisions, and amendments as the protocol says. If issues require plan changes,
   propose them under ## Amendments. Never edit the plan, the task file, or any ADR.
3. Return: issues found, decisions required, amendments proposed, status.

IMPORTANT — you cannot interact with the user. Do NOT call AskUserQuestion. For any
decision point, write a structured entry in ## Decisions Required and continue with the
best-default option.
```
