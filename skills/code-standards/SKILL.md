---
name: code-standards
description: Language-agnostic coding standards — minimal-code discipline (the ladder), naming, immutability, error handling, failure paths, correctness pitfalls, database migrations, type safety, API design, file organisation, comments, and code smells. Use when starting a module, reviewing for maintainability, refactoring to convention, or deciding how much code to write.
origin: ECC
---

# Coding Standards & Best Practices

Universal standards for starting a project or module, reviewing for maintainability, refactoring
to convention, setting up lint/format/type-check rules, or onboarding contributors.

Language-agnostic. Reference examples are TypeScript-flavoured; language and framework depth lives
in the skills under § Related skills.

## Principles

**Readability first** — code is read more than written. Clear names, self-documenting over
commented, consistent formatting.

**KISS** — the simplest solution that works. No over-engineering, no premature optimisation.
Understandable beats clever.

**DRY** — every piece of knowledge has one authoritative home: a business rule, a validation, a
constant, a schema, a query, an error message. Extract a second copy of the same knowledge at once,
because copies drift apart. No copy-paste programming. Similar-looking code that encodes different
knowledge is not duplication (§ Rule of Three).

**YAGNI** — don't build before it's needed. Avoid speculative generality; add complexity when
required, refactor when it arrives.

The ladder below is how KISS, DRY, and YAGNI get applied in practice.

## Build the least code that works

Do things efficiently, not carelessly. Each action needs a purpose. Do not over-engineer. The best
code is the code never written.

No drift back to over-building. This is a reflex, not an occasional review pass.

### The ladder

Stop at the first rung that holds:

1. **Does this need to exist at all?** Speculative need = skip it, say so in one line. (YAGNI)
2. **Already in this codebase?** A helper, util, type, or pattern that already lives here → reuse
   it. Look before you write; re-implementing what's a few files over is the most common slop.
3. **Stdlib does it?** Use it.
4. **Native platform feature covers it?** `<input type="date">` over a picker lib, CSS over JS,
   DB constraint over app code.
5. **Already-installed dependency solves it?** Use it. Never add a new one for what a few lines
   can do.
6. **Can it be one line?** One line.
7. Only then: the minimum code that works.

For rungs 2–5, `/search-first` is the workflow that answers them — use it instead of guessing.

The ladder runs *after* you understand the problem, not instead of it. Read the task and the code
it touches first, trace the real flow end to end, then climb. Two rungs work → take the higher one
and move on. The first lazy solution that works is the right one, once you know what the change
has to touch.

### Bug fix = root cause, not symptom

A report names a symptom. Before you edit, grep every caller of the function you're about to
touch. The lazy fix *is* the root-cause fix: one guard in the shared function is a smaller diff
than a guard in every caller, and patching only the path the ticket names leaves every sibling
caller still broken. Fix it once, where all callers route through.

### Rules

- No unrequested abstractions: no interface with one implementation, no factory for one product,
  no config for a value that never changes.
- No boilerplate, no scaffolding "for later". Later can scaffold for itself.
- Deletion over addition. Boring over clever; clever is what someone decodes at 3am.
- No wrapper that only delegates. No parameter, export, or import that nothing uses.
- No check for a state the types or the caller already rule out. Validate at trust boundaries, not
  between your own functions.
- Comment only what the code cannot say, and delete commented-out code (`references/comments.md`).
- After an implementation pass, cut what carries nothing. The cleanup pass is
  `/multi-agent-handbook` § 4.
- Fewest files possible. Shortest working diff wins, but only once you understand the problem.
  The smallest change in the wrong place isn't lazy, it's a second bug.
- Complex request? Ship the lazy version and question it in the same response: "Did X; Y covers
  it. Need full X? Say so." Never stall on an answer you can default.
- Two stdlib options, same size? Take the one that's correct on edge cases. Lazy means writing
  less code, not picking the flimsier algorithm.
- Mark deliberate simplifications that cut a real corner with a known ceiling (global lock, O(n²)
  scan, naive heuristic).
- Hardware is never the ideal on paper: a real clock drifts, a real sensor reads off, a PCA9685
  runs a few percent fast. Leave the calibration knob, not just less code. The physical world
  needs tuning a minimal model can't see.

### Output

Code first. Then at most three short lines: what was skipped, when to add it. No essays, no
feature tours, no design notes. If the explanation is longer than the code, delete the
explanation. Every paragraph defending a simplification is complexity smuggled back in as prose.

Pattern: `[code] → skipped: [X], add when [Y].`

Explanation the user explicitly asked for (a report, a walkthrough, per-phase notes) is not debt.
Give it in full. The rule is only against unrequested prose.

This governs what you build, not how you talk.

### Intensity

| Level | What changes |
|---|---|
| `lite` | Build what's asked, but name the lazier alternative in one line. User picks. |
| `full` | The ladder enforced. Stdlib and native first. Shortest diff, shortest explanation. **Default.** |
| `ultra` | YAGNI extremist. Deletion before addition. Ship the one-liner and challenge the rest of the requirement in the same breath. |

Example — "Add a cache for these API responses."

- **lite:** "Done, cache added. FYI: `functools.lru_cache` covers this in one line if you'd rather
  not own a cache class."
- **full:** "`@lru_cache(maxsize=1000)` on the fetch function. Skipped custom cache class, add when
  `lru_cache` measurably falls short."
- **ultra:** "No cache until a profiler says so. When it does: `@lru_cache`. A hand-rolled TTL
  cache class is a bug farm with a hit rate."

### When NOT to be lazy

Never simplify away: input validation at trust boundaries, error handling that prevents data loss,
security measures, accessibility basics, anything explicitly requested. If the user insists on the
full version, build it and don't re-argue.

Never be lazy about understanding the problem. The ladder shortens the solution, never the
reading. Trace the whole thing first — every file the change touches, the actual flow — before
picking a rung. Laziness that skips comprehension to ship a small diff is the dangerous kind: it
dresses up as efficiency and ships a confident wrong fix. Read fully, then be lazy.

### Tests for lazy code

`/tdd-standards` owns testing and takes precedence for product code — features, bug fixes, and
refactors routed there get its full workflow and coverage expectations.

Outside that scope (one-off scripts, spikes, throwaway tooling), lazy code without its check is
still unfinished. Non-trivial logic — a branch, a loop, a parser, a money or security path —
leaves ONE runnable check behind: the smallest thing that fails if the logic breaks. An
assert-based `demo()` / `__main__` self-check, or one small `test_*.py`. No frameworks, no
fixtures, no per-function suites unless asked. Trivial one-liners need no test; YAGNI applies to
tests too.

## Reference material

| Topic | File |
|---|---|
| Variable, function, and file naming | `references/naming-conventions.md` |
| Immutability, error handling, async/await, type safety | `references/patterns.md` |
| REST conventions, response format, schema input validation | `references/api-design.md` |
| Application and route file layout | `references/project-structure.md` |
| When to comment, and doc-comment patterns | `references/comments.md` |
| Query shape and result bounding | `references/performance.md` |
| Before/after examples of each anti-pattern | `references/code-smells.md` |
| Timeouts, retries, idempotency, error context, logging | `references/failure-paths.md` |
| Time, money, ordering, text, absence, config, resources | `references/correctness.md` |
| Schema design, migrations, backfills | `references/database.md` |
| Refactoring: when, safe steps, DRY, control flow | `references/refactoring.md` |

Load the matching reference before you write an outbound call, a retry, a queue consumer, a
timestamp, a money value, a list endpoint, a migration, or a refactor.

## Scope discipline

Change what the task names. Nothing else.

- Adjacent code stays as found — its formatting, comments, naming, and neighbouring functions.
- Working code outside the task stays unrefactored.
- Pre-existing dead code stays. Report it; do not delete it.
- A problem in adjacent code goes in the report, not the diff.
- A root-cause fix that edits every caller is in scope, because the task is the bug.

## Reduce Complexity

Complexity comes from dependencies and obscurity, not line count — a shorter file that's harder to
trace is not simpler, and a dense one-liner collapsing three decisions into unreadable code is not
a win. Never minimize line count as a goal in itself.

- **Deep modules.** A simple interface hiding real work beats a thin wrapper that exposes its
  internals. Fewer, deeper modules over many shallow ones (Ousterhout).
- **Rule of Three.** For similar-looking code that encodes different knowledge, tolerate the
  duplication through the second occurrence and extract on the third. Abstracting on the first or
  second usually locks in the wrong shape (Fowler). It does not apply to duplicated knowledge
  (§ Principles, DRY).
- **Tidy what you change.** Clean up the lines your change already touches, in the same change —
  not a separate cleanup pass. Leave the rest of the file as found (§ Scope discipline).
- **Scope review findings.** When a review flags gaps, fix what breaks correctness or the stated
  requirement. Extra abstraction layers, defensive branches for cases that can't happen, and
  speculative config suggested by a reviewer are optional, not findings to chase — chasing all of
  them is how over-engineering gets introduced after the fact.

### Checkable limits

Lint-enforced ceilings, not targets to hit exactly. Flag when crossed; don't rewrite working code
just to shave a line.

| Signal | Ceiling | Source |
|---|---|---|
| Function length | 50 lines | ESLint `max-lines-per-function` default |
| Nesting depth | 4 levels | ESLint `max-depth` default |
| Parameters | 3-4 | ESLint `max-params` default |
| File length | 300 lines (100-500 band) | ESLint `max-lines` |
| Cyclomatic / cognitive complexity | 10-20 per function | McCabe's original heuristic; SonarQube's Cognitive Complexity default (15) |

These are long-standing convention, not a validated productivity study — cyclomatic complexity,
cognitive complexity, and the maintainability index all correlate heavily with raw line count and
are contested as predictors of real maintainability. Treat a crossed ceiling as a prompt to look,
not a score to optimize — gaming one by collapsing logic into denser code defeats the point.

Also watch for magic numbers, dead code, and inconsistent naming. Examples in
`references/code-smells.md`.

## Related skills

- `/search-first` — answers ladder rungs 2–5 before you write custom code.
- `/tdd-standards` — testing standards; authoritative for product code.

### Language and framework skills

Load the one that matches the code you are writing.

| Working in | Skill | Pairs with |
|---|---|---|
| JavaScript, TypeScript | `/js-ts-patterns` | `/react-patterns` for React |
| Python | `/python-patterns` | `/twelve-factor-standards` for services |
| React | `/react-patterns` | `/js-ts-patterns`, `/graphql-patterns` |
| GraphQL | `/graphql-patterns` | `/security-review` for resolver auth |
| Kubernetes manifests, Helm | `/k8s-deploy` | `/twelve-factor-standards` |
| Bash, Makefile | `/shell-patterns` | `/k8s-deploy` for deploy targets |
