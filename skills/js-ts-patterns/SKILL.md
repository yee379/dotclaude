---
name: js-ts-patterns
description: JavaScript and TypeScript language guidance for types, modules, async behavior, errors, and tooling. Use with the repository runtime/compiler versions; pair with react-patterns for React.
license: MIT
---

# JavaScript and TypeScript Patterns

Use for language-level decisions in JS/TS. Follow the repository's runtime, module system,
compiler, and tooling conventions before recommending migrations. Check installed versions before
using version-sensitive APIs or configuration. React behavior belongs to `react-patterns`.

## Types and modules

Prefer strict checking for new code. Consider `noUncheckedIndexedAccess` and
`exactOptionalPropertyTypes` explicitly; they are separate from `strict`. Choose module/module
resolution settings for the actual Node or bundler pipeline, not a universal tsconfig template.
Do not weaken checks simply to silence an error; investigate its cause and use narrowly justified
exceptions where needed.

Use `unknown` and narrowing at untrusted boundaries. Type assertions do not validate runtime data.
Use discriminated unions for genuinely distinct states and exhaustiveness checks where adding a
variant must update callers. `satisfies` validates assignability while preserving useful inferred
shape; it does not make all mutable property values literal types.

Prefer literal unions or constant objects when they fit. If using enums, consider emitted code and
package compatibility. Ambient `const enum` declarations cause `isolatedModules` compatibility
problems; do not claim every local const enum is incompatible. Branded IDs can prevent accidental
mix-ups when the benefit warrants constructors and runtime validation.

Preserve existing CJS/ESM compatibility. For new packages choose exports against supported consumer
runtimes; ESM-only publishing is not universally compatible, especially with top-level await.
Node type stripping and `tsx` execute compatible TypeScript without type-checking it. Run a
separate checker such as `tsc --noEmit`. Check the installed Node version's syntax support;
`tsconfig` settings do not automatically transform code in Node's native type-stripping mode.

## Async and failure behavior

Run independent work concurrently when resource limits and ordering allow. Use bounded concurrency
for large collections. `Promise.all` rejects on a failure but does not cancel sibling operations;
`allSettled` is useful when each outcome must be inspected. Avoid `forEach(async ...)` when its
discarded promises would lose ordering or errors.

Await, return, or handle promises. `void task()` only marks a discarded result; it does not handle
rejection. Fire-and-forget work needs an explicit rejection handler and an owner for its lifetime.
Pass cancellation/deadline signals where supported and clean up listeners you install. Do not
claim generic leaks for platform signal helpers without version-specific evidence.

Inside a try/catch, `return await operation()` lets the local catch handle rejection; returning the
promise directly changes that behavior. Preserve error context with `cause`, narrow caught values,
and distinguish expected domain errors from operational failures. Use an explicit result union
when callers need to handle expected outcomes; do not impose a Result library project-wide.

## State, inputs, and tooling

Use `??` when only null/undefined should select the default. Give absent, loading, invalid, and
cleared states distinct meanings when the API needs them. `readonly`, `as const`, and `Readonly`
are compile-time and generally shallow; they are not runtime security boundaries. Preserve input
ownership contracts; mutation may be legitimate when explicitly part of an API.

Use the existing formatter/linter/test runner. Configure type-aware linting where useful, with
settings compatible with installed versions. Do not migrate tools or monorepo build structure
based only on popularity. Suppressions need a narrow reason; `@ts-expect-error` can detect when a
previously expected error disappears. Avoid unnecessary casts, non-null assertions, and barrel
exports, but evaluate actual API and build needs rather than enforcing blanket bans.

## Baseline configuration

Starting point for a new project. Adapt `module` to the real pipeline and check each flag against
the installed TypeScript version.

```jsonc
// tsconfig.json
{
  "compilerOptions": {
    "strict": true,
    "noUncheckedIndexedAccess": true,
    "exactOptionalPropertyTypes": true,
    "verbatimModuleSyntax": true,
    "noImplicitOverride": true,
    "module": "nodenext", // or "preserve" + noEmit when a bundler transpiles
    "skipLibCheck": true
  }
}
```

```javascript
// eslint.config.js
import tseslint from "typescript-eslint";

export default tseslint.config(
  tseslint.configs.recommendedTypeChecked, // strictTypeChecked only if the team is TS-fluent
  { languageOptions: { parserOptions: { projectService: true } } },
);
```

## Verification

Use `tdd-standards` for behavior checks. Run the repository's type checker, lint, and relevant tests
for changed code. Check examples against pinned versions; runtime execution does not establish
type correctness. Report unsupported runtime assumptions and unavailable checks.

Authoritative references for version-specific claims:

- https://www.typescriptlang.org/docs/handbook/
- https://nodejs.org/api/typescript.html
- https://tsx.hirok.io/typescript
- https://typescript-eslint.io/rules/no-floating-promises/
