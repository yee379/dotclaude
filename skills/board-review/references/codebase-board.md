# Software Board Configuration

Use available delegation and inherit the session model unless an authorized routing policy says
otherwise. These are domain choices, not a requirement to launch every reviewer for every plan.
All reviewers follow [subagent-protocol.md](subagent-protocol.md): read a fixed snapshot and return
findings/proposed amendments without editing shared files.

| Reviewer | Code | Include when | Main inputs |
|---|---|---|---|
| research | dr | Unverified technology, dependency, or feasibility assumptions matter. | Problem, goals, design, assumptions. |
| codebase-arch-review | ar | Boundaries, ownership, stores, consistency, or topology change. | Goals, design, constraints, affected flows. |
| codebase-eng-review | er | Implementation behavior, interfaces, or verification need review. | Requirements, design, implementation and test plan. |
| doc-review | dc | User/operator docs, commands, config, APIs, or runbooks are affected. | Intended behavior and affected surfaces. |
| security-review | sr | Trust boundaries, sensitive data, inputs, auth, secrets, or exposure change. | Design, entrypoints, controls, deployment assumptions. |
| codebase-ux-review | ux | Users encounter changed CLI/UI/API, docs, onboarding, or workflows. | Actors, goals, design, user-visible failures. |

Provide relevant excerpts plus the full snapshot path and reviewed source revision. A narrow
excerpt must not hide cross-domain contracts. Record included/skipped domains and why.

Verdicts, reruns, archival, and task status are owned by `board-review/SKILL.md`; do not duplicate
that state machine here. Reviewers propose ADRs, test matrices, and doc changes for the single
writer. A member's standalone editing instructions do not override this board contract.
