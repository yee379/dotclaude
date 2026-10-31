---
name: agentic-standards
description: Shared engineering standards for evidence-based agent execution and clear persistent artifacts. Use when coordinating authorized agent work or writing PRs, ADRs, reports, and review findings.
metadata:
  origin: ECC
---

# Agentic Engineering Standards

Use when coordinating agent work or writing persistent engineering artifacts. These are shared
principles; task state belongs to `prd-workflow`, isolation to `git-worktree`, implementation
scope to `code-standards`, and test selection to `tdd-standards`.

## Execution

Define the accepted outcome and an observable check before implementation. Capture a baseline
when it helps distinguish improvement from regression. Break complex work into coherent,
independently verifiable units with explicit dependencies; time estimates are heuristics.

Use available models and tools. Inherit the session model by default; change routing only under
an applicable authorized policy. Do not hardcode another provider's model names. Delegate only
when authorized and useful, with clear scope, inputs, outputs, and isolated writers. Read-only
reviewers return findings; a single owner reconciles shared edits.

Verify changed behavior and relevant failure paths, compare against the baseline, and report
remaining gaps. Track cost/time when the task or evaluation needs it; do not add telemetry
ceremony to every edit. Evidence of success matters more than the number of agents or steps.

Preserve unrelated user changes. Commit coherent units according to repository/session policy;
report whether work is committed. A request to implement does not automatically authorize
external communication, pushing, merging, publication, or deployment.

## Writing Standards for Agent-Authored Prose

Persistent artifacts must make sense without the conversation. State the problem, resulting
behavior, evidence, and relevant limits. Use concrete language and ordinary sentences. Match
structure and detail to the reader; do not force a fixed number of lines or sections.

- Distinguish observed facts, derived conclusions, assumptions, and proposals.
- Cite important claims; never invent measurements, results, or sources.
- Explain consequential trade-offs and failure behavior, not every routine implementation step.
- Follow repository conventions for commits and PRs; use concise, descriptive subjects.
- Remove generic praise, repeated summaries, and prose that carries no task-specific information.

Load only the applicable reference:

- [references/technical-prose.md](references/technical-prose.md): generated PRDs, ADRs, reports,
  runbooks, findings, and README sections.
- [references/no-ai-slop.md](references/no-ai-slop.md): editing or auditing prose for clarity.
- [references/no-ai-slop-eval.md](references/no-ai-slop-eval.md): a focused prose quality check.

## Completion

Report the outcome, meaningful validation, and unresolved limitations. State failures or blocked
actions accurately. Keep recoverable task state across sessions; compaction does not reset the
user's decisions or the objective. Prefer explicit contracts, stable boundaries, and deterministic
checks over hidden conventions that future agents would have to rediscover.
