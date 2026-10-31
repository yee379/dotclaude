# How to Ask Questions During Review

This protocol applies to all codebase review skills (arch-review, eng-review, design-review). Each skill may add domain-specific criteria for option evaluation.

## Core rules

- **Resolve facts yourself first.** Answer factual questions from the request, repository, and available evidence before asking. Ask only for missing constraints, consequential preferences, or authorization the next action needs. Existing session decisions remain valid.
- **Batch independent issues** into one AskUserQuestion call (up to four questions). Ask dependent issues in sequence when an answer changes the next decision.
- Describe the problem concretely — what structural decision is wrong, what the consequences are, where it shows up in production.
- Present 2-3 options including "do nothing" where reasonable.
- For each option: effort, reversibility, operational cost, innovation tokens spent.
- **Map reasoning to a specific instinct or engineering principle.** One sentence connecting the recommendation to the reasoning (boring by default, data gravity, failure domain isolation, minimal diff, explicit over clever, etc.).
- Label with issue NUMBER + option LETTER (e.g., "3A", "3B").
- **Escape hatch:** If a section has no issues, say so and move on. If an issue has an obvious answer with no real alternatives, state what you'll do and continue — don't waste a question on it. Only use AskUserQuestion when there is a genuine decision with meaningful tradeoffs.
- For each option, state effort, risk, and maintenance burden in one line. If the complete option costs only marginally more than the shortcut, recommend the complete option. Do not invent precise effort estimates or productivity multipliers to make an option look cheaper.
- Continue unaffected work while a consequential decision is pending. Record unresolved choices; silence is not approval.

## In subagent mode (inside /board-review)

Suppress AskUserQuestion entirely. For every decision point, write a structured `### Decision:` entry in `## Decisions Required` in the assigned artifact and continue with the best safe default. Document the assumption, and mark any consequential choice as unresolved rather than deciding it for the user.
