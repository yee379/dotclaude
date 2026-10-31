---
name: shell-patterns
description: Bash, POSIX-shell, and Make guidance for safe argument handling, failure semantics, resources, portability, and verification.
metadata:
  origin: local
---

# Shell and Makefile Patterns

Use shell for process orchestration. Choose Python or another language when parsing, data models,
complex state, or error handling make shell hard to verify; branching alone is not a reason to
rewrite flag parsing or cleanup. Preserve the script's documented shell and target platforms.

## Bash execution and errors

For Bash scripts, a common baseline is:

```bash
#!/usr/bin/env bash
set -euo pipefail
```

Understand its exceptions. `set -e` is suppressed in several conditional contexts and can also be
suppressed within a called function in those contexts. `local value=$(cmd)` masks cmd's status;
declare first, then assign/check. `pipefail` can expose SIGPIPE when a downstream command such as
`grep -q` exits early. Handle expected nonzero results explicitly rather than appending `|| true`
to unrelated work. `set -u` needs explicit defaults for optional variables.

## Arguments, paths, and data

- Quote expansions (`"$value"`, `"$@"`) unless splitting/globbing is deliberate and documented.
- Store argument lists in arrays, not strings; avoid eval and shell construction from input.
- Use `--` before variable paths when the command supports it. Validate destructive destinations
  against intended boundaries; a nonempty variable alone does not make a deletion safe.
- Never parse `ls`. Use safe globs or NUL-delimited paths; preserve whitespace with `IFS= read -r`.
- Use `printf '%s\n' "$value"` for arbitrary text; parse JSON with a real parser such as jq.
- Send errors to stderr and return meaningful status. Preserve the failing command's context.
- Do not expose secrets in argv, trace output, logs, or artifacts. Prefer the tool's supported
  secure input method; environment variables are not universally private either.

## Resources and structure

Use `mktemp` and arrange cleanup immediately after successful acquisition. Quote paths inside
cleanup traps and avoid overwriting an existing trap without preserving its purpose. Guard every
`cd`, or use tool working-directory flags. Keep larger scripts in functions with scoped variables;
reject unknown arguments and check required dependencies before side effects.

A dry-run mode must accurately show its plan; it does not prove the real operation is correct or
safe. Add behavioral checks for meaningful branching/failure paths when warranted by risk.

## Portability and tooling

Declare the supported shell/version. Target Bash 3.2 only when supporting the system Bash on
macOS; a declared modern Bash dependency is also valid. Account for GNU/BSD utility differences.
For POSIX sh, use its syntax and test on the target shell; ShellCheck passing alone does not prove
portability. Run ShellCheck and shfmt according to repository policy, keeping necessary suppressions
narrow and justified. Avoid unrelated formatting churn.

## Makefiles

Declare non-file targets in `.PHONY`; use recipe tabs unless the project deliberately configures
another prefix. Each recipe line normally runs in a separate shell: use `$(MAKE) -C <dir>` or an
appropriate chained command when directory state matters. Write shell variables as `$$name`.
Choose `SHELL` and flags for supported Make/shell versions; do not assume GNU Make features on
older system Make. Keep defaults overridable and validate required inputs before mutation.

Make repeated execution safe where appropriate. Separate inspect/diff targets from apply/delete
operations, and keep long recipes in scripts. A target name or dry-run flag does not itself grant
authorization for cluster mutation, installation, or deletion.
