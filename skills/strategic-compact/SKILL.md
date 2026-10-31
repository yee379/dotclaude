---
name: strategic-compact
description: Preserve recoverable task state and suggest host-supported compaction at useful boundaries in long sessions.
metadata:
  origin: ECC
---

# Strategic Compaction

Preserve recoverable state before context compaction in long or multi-phase sessions. Suggest
compaction when context pressure or a substantial phase boundary makes it useful; a fixed number
of tool calls alone is not evidence that compaction is needed.

## Persist a handoff

Use an existing task file or a concise session note. Record:

- Objective, accepted requirements, constraints, and user preferences.
- Decisions and authorization already given, plus unanswered consequential questions.
- Working paths, branch/revision, modified files, and uncommitted work.
- Checks run, their results, and unavailable validation.
- Failed approaches with their decisive evidence when relevant.
- The next concrete action and any dependencies or blockers.

Avoid copying whole logs, secrets, or obsolete plans. Verify the note is readable and current.
Use a memory service only if available and suitable for this information; files suffice.

## Choose the boundary

Research-to-design or design-to-implementation transitions are often useful opportunities. During
debugging or partial edits, preserve the active hypothesis and reproduction first. Do not compact
merely to erase a failed approach; keep the evidence that prevents repeating it.

Compaction commands, automatic summaries, and hook APIs vary by host. Use the host's supported
capability and explain what to retain. Do not assume a specific slash command, task-list service,
or MemPalace tool is available, or claim that spoken user preferences are necessarily lost.

After compaction, read the handoff and current source state. Continue the existing task and respect
its accepted decisions; do not restart the interview or treat compaction as new authorization.

## The reminder hook

`suggest-compact.js` is registered in `settings.json` as a PreToolUse hook on Edit and Write. It
counts those calls in `claude-tool-count.json` under the system temp directory, resets the count
after 24 hours, and prints a stderr reminder at `COMPACT_THRESHOLD` calls (default 50) and every 25
calls after that. It does not count Read, Bash, or other tools. The reminder is a prompt to look for
a boundary, not evidence that compaction is needed. When it fires, check the boundary and write the
handoff first.
