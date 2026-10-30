> Examples are TypeScript. The principles are language-agnostic.

Refactoring changes structure and leaves behaviour the same. A change in behaviour is a feature or
a fix, and it goes in its own step.

## When to refactor

- The task needs it: the change cannot be made cleanly without it, or the task is the refactor.
- Your change would add a second copy of knowledge that already exists. Reuse or extract it.
- Never while tests are RED. Get to GREEN first (`/tdd-standards` Step 3).
- Not otherwise. Adjacent working code stays as found. Report the problem; do not fix it
  (`SKILL.md` § Scope discipline).

## Make it safe first

- Code with tests: run them. They must be green before the first step.
- Code with no tests: write a characterization test first. It records what the code does now,
  including odd outputs, and it runs green against the old code. Test through the public
  interface.
- Take one behaviour-preserving step at a time: rename, extract, inline, or move. Run the tests
  after each step. When a step turns them red, undo the step. Do not debug forward.
- Commit a refactor apart from any behaviour change, with a `refactor:` message. A revert or a
  bisect then lands on one or the other.

## DRY: one home for each piece of knowledge

Ask: when this rule changes, how many places must I edit? More than one means duplicated
knowledge, and the copies will drift apart. One copy gets the fix and the others keep the bug.

- Knowledge means a business rule, a validation, a constant, a type or schema, a query, an error
  message, a config key, an API contract, or a formula. Give each one authoritative definition.
  Derive the rest from it: generate types from the schema, and build validators from the schema.
- Extract the second copy of the same knowledge at once. Do not wait for a third.
- Look for an existing home before you write (ladder rung 2 in `SKILL.md`). A second copy of
  something that already exists is the most common DRY failure.
- Similar-looking code that encodes different knowledge is not duplication. Two handlers with the
  same shape and different business meaning stay separate until the Rule of Three says otherwise.
- In tests, keep each test readable on its own. Share setup with builders and fixtures. Do not
  move assertions into a helper that hides what the test checks.
- When an extracted function grows flag parameters to serve callers that have drifted apart,
  inline it back into the callers. Then extract again along the difference that is real.

## Simplify control flow

- Handle the exceptional case first and return, so the main path stays unindented.
- Write no `else` after `return`, `throw`, or `continue`.
- Replace a boolean flag parameter that switches behaviour with two named functions.
- Name a compound condition.
- Replace an `if/else` or `switch` chain on a type with a lookup table, or with a discriminated
  union and an exhaustiveness check (`/js-ts-patterns`).
- Give a function one level of abstraction. It either calls named steps or does the detail work.
  It does not do both.
- Name conditions positively: `isReady`, not `isNotReady`.
- Replace a variable that changes meaning through the function with separate named constants.
- When many branches mutate the same variable, move each branch into a small function that
  returns its value.

```typescript
// ❌ BAD: nesting, a flag, and an unnamed condition
function refund(order: Order, force: boolean) {
  if (order.isPaid) {
    if (!order.isShipped || force) {
      return issueRefund(order)
    } else {
      throw new Error('Order already shipped')
    }
  }
}

// ✅ GOOD: guard clauses, and two named functions instead of the flag
function refund(order: Order) {
  if (!order.isPaid) return
  if (order.isShipped) throw new Error('Order already shipped')
  return issueRefund(order)
}
const forceRefund = (order: Order) => order.isPaid && issueRefund(order)
```

## Split along a real boundary

Split a long function where it holds a distinct step that deserves its own name. Do not split to
get under the 50-line signal. A helper that is called once, with a name that restates its body,
makes the reader jump between two places. That is the shallow module `SKILL.md` § Reduce
Complexity warns about. A function that reads top to bottom as one sequence stays whole.

## Stop when the next step is not simpler

Simpler means fewer branches, fewer places to look, and fewer names to hold in mind. It does not
mean fewer lines. If a reader new to the file would not follow the result more easily, revert the
step.
