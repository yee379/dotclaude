> Examples are TypeScript. The principles are language-agnostic.

## Comment what the code cannot say

A comment earns its place when it gives the reader something the code does not: why a choice was
made, a constraint, a unit, a side effect, or a link to the bug or spec behind it. A comment that
restates the code adds a line to read and a line to keep in sync.

```typescript
// ✅ GOOD: explains WHY
// Use exponential backoff to avoid overwhelming the API during outages
const delay = Math.min(1000 * Math.pow(2, retryCount), 30000)

// Deliberately using mutation here for performance with large arrays
items.push(newItem)

// ❌ BAD: states the obvious
// Increment counter by 1
count++

// Set name to user's name
name = user.name
```

If a comment explains confusing code, try a better name or an extracted function first. Comment
what is left.

## Delete code, do not comment it out

Version control keeps the history. Commented-out code goes stale, and the reader cannot tell
whether it is a warning, a draft, or something that still matters.

## Keep history out of the code

A comment describes the code as it is now. "Added for ticket 412", "was a loop before", and "old
approach" belong in the commit message or the PR. They go stale at the next edit.

## No narration, no banners

Do not write `// Step 1`, `// ---- helpers ----`, or `// end of function`. If a function needs
section labels to be readable, split it into named functions.

## Change the comment with the code

Update or delete a comment in the same edit that changes the code it describes. A stale comment
misleads more than a missing one.

## Give a TODO an owner

Write `// TODO(name): reason` or link a ticket. A bare `TODO` has no one to act on it, so delete it.
A TODO that records work the current task should have done is unfinished work, not a comment.

## Document a public API for what its signature omits

Add a doc comment to a public API only when it says something the name and types do not: units,
ranges, side effects, ordering, lifetime, or the errors it throws. Never repeat parameter names,
types, or defaults. Skip the doc comment when the signature already says everything.

```typescript
// ❌ BAD: every line repeats the signature
/**
 * Searches markets.
 *
 * @param query - The search query
 * @param limit - The limit (default: 10)
 * @returns The markets
 */
export async function searchMarkets(query: string, limit = 10): Promise<Market[]> { }

// ✅ GOOD: says what the signature cannot
/** Best match first, ranked by semantic similarity. Throws if the embedding service is down. */
export async function searchMarkets(query: string, limit = 10): Promise<Market[]> { }
```
