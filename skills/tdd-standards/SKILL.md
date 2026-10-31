---
name: tdd-standards
description: Select and write behavior-focused regression tests for features, fixes, and refactors using vertical red-green-refactor slices when useful. Follow repository thresholds and choose test layers by risk.
metadata:
  origin: ECC
---

# Behavior-Focused Testing

Use for features, bug fixes, and refactors. Verify observable behavior through stable interfaces,
with tests that fail for the intended defect and survive irrelevant implementation changes.
The repository's verification policy and the user's scope govern the required gates.

## Select the evidence

Read existing tests and the accepted requirements. Identify changed domain rules, state
transitions, authorization, boundary values, side effects, and meaningful failure paths. Reuse
an approved plan; do not ask the user to reconfirm interfaces, tests, or versions already settled.
Ask only when a material behavior or constraint is genuinely missing.

Choose the cheapest check that establishes the behavior:

- Unit: pure rules, calculations, guards, and local state transitions.
- Integration: persistence, protocol/framework boundaries, authorization, and component interactions.
- E2E: critical user or operational flows whose wiring lower-level tests cannot establish.

Not every change needs every layer. Follow existing runners rather than imposing Playwright,
Jest, or a new framework. For reversible low-impact changes, existing checks or inspection may
suffice; do not add a test that merely repeats the implementation.

## Red → green → refactor

For changed behavior that warrants a new regression test:

1. Write one meaningful failing test through the relevant interface. Run it and confirm the
   failure is the missing behavior, not a fixture or import error.
2. Implement enough to satisfy that behavior without anticipating unrelated features.
3. Run the test, then add the next relevant behavior/failure case as another vertical slice.
4. Refactor while relevant tests remain green, keeping unrelated cleanup out of scope.

When reproducing a production failure is unavailable or unsafe, use a faithful local boundary
or fixture and report its limits. Never claim a red/green cycle that was not run.

## Test quality

Prefer assertions on returned state, persisted effects, emitted messages, or denied access.
A collaborator call is meaningful when it is itself part of an external boundary contract, such
as a payment request or an audit event; arbitrary private helper calls are not a stable contract.

Mock unavailable or costly external systems at an adapter boundary, not the rule under test.
An owned adapter may be replaced by a fake in higher-level tests; verify its real behavior in
separate integration/contract checks when relevant. Use deterministic clocks/data rather than
sleeping or relying on ambient state. Restore fixtures and overrides even when a test fails.

Load details selectively:

- [references/examples.md](references/examples.md): selectors, isolation, state/behavior examples.
- [references/mocking.md](references/mocking.md): choosing and implementing test boundaries.
- `codebase-eng-review/references/test-adequacy-rubric.md` in the installed skills directory:
  assertion strength, flakiness, over-mocking, and mutation reasoning.

## Coverage and completion

Meet the repository's applicable coverage thresholds; distinguish changed-code and whole-project
measurements. Conventional line/branch coverage ranges from 0 to 100 percent, and execution alone
is not evidence of a useful assertion. Do not impose a new global threshold or claim that unit,
integration, and E2E coverage percentages can simply be added.

Cover the domain rules and failure paths the change alters. Explain relevant exclusions and
residual gaps; list adjacent untested behavior as follow-up rather than expanding this task.
Choose runtime budgets from project needs and measured suite behavior, not a universal deadline.

Run the project's relevant tests plus required lint/type/build checks. Broaden testing for affected
contracts or new concerns, not by automatically repeating every passing suite. Report exact checks,
failures, and unavailable validation. Do not mark the change verified while a required check remains
unresolved, and do not disable a failing check to manufacture success.
