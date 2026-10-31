---
name: react-patterns
description: React guidance for component ownership, controlled inputs, hooks, async state, accessibility, and verification. Preserve the existing framework and state-management conventions.
license: MIT
---

# React Patterns

Use existing React, state-management, data-fetching, and styling conventions. Check the project's
React/framework versions before using newer APIs. Prefer components and hooks that express a
clear ownership boundary; composition and props are both valid when they keep the API simple.

## Components and input state

Type the relevant props; do not add configuration or extension points for hypothetical users.
Use semantic HTML, accessible labels/errors, stable list keys, and explicit button behavior where
forms could submit accidentally. Forward DOM props deliberately when that is part of the API.

Distinguish component ownership from DOM input control. An input with `value` and an `onChange`
that updates React state is controlled even when that state is local to the component. An
uncontrolled input keeps its value in the DOM and can be read via FormData or a ref:

```tsx
function SearchForm({ onSearch }: { onSearch: (query: string) => void }) {
  return (
    <form onSubmit={(event) => {
      event.preventDefault();
      onSearch(String(new FormData(event.currentTarget).get('query') ?? ''));
    }}>
      <label>Search <input name="query" defaultValue="" /></label>
      <button type="submit">Search</button>
    </form>
  );
}
```

Choose controlled or uncontrolled fields according to validation and interaction needs. Do not
switch an input between modes during its lifetime. See https://react.dev/reference/react-dom/components/input.

## Hooks and async data

Derive values during render when they follow directly from props/state. Use effects for
synchronization with external systems, with accurate dependencies and cleanup. Extract a custom
hook when it encapsulates reusable behavior or a meaningful boundary, not merely to move lines.
Call hooks unconditionally at the top level of a component or custom hook. Branch on an option
instead of wrapping the call: `useQuery(ADMIN_QUERY, { skip: !isAdmin })`, never
`if (isAdmin) { useQuery(ADMIN_QUERY) }`.

Prefer the project's framework/data-fetching facility for remote data. For manual effect-based
fetches, define loading/error/stale-data behavior and prevent obsolete requests from updating
state. Clear an old error on a new request or successful response; otherwise success can retain
an earlier failure. Abort work when supported, or ignore stale results with effect cleanup.
A cancellation flag prevents stale updates; it does not cancel the network request itself.

Represent distinct states explicitly when independent booleans permit impossible combinations.
A reducer is useful for complex transitions; simple local state does not need a state machine.

## Shared state and GraphQL

Keep state near its owners. Use context for suitable shared values; consider provider identity
and update frequency. Preserve an existing Redux/Zustand/other store rather than migrating by
preference. For new app-wide client state, default to Zustand over Redux unless the project's
conventions differ. Do not add a global store for state already managed by a query cache or local
form.

For GraphQL, use `graphql-patterns` for API contracts and server behavior. Check the installed
Apollo/urql version for hooks, skip behavior, optimistic updates, cache identity, and test helpers.
Treat optimistic state as provisional and define error/reconciliation behavior.

## Performance and testing

Load [references/performance.md](references/performance.md) after profiling identifies a relevant
rendering, bundle, or list problem. Do not scatter memoization as a default style rule; consider
compiler/framework behavior in the actual project.

Load [references/testing.md](references/testing.md) for accessible React Testing Library queries
and integration examples. Use the installed library version and `tdd-standards` to select checks.
Verify observable interactions, validation, loading/failure/recovery, and accessibility relevant
to the change. Include state transitions such as failed fetch followed by success when affected.
Run the project's type/build checks as well as relevant tests; report unavailable verification.
