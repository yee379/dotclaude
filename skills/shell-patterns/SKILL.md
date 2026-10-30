---
name: shell-patterns
description: Bash and Makefile standards — strict mode and its limits, quoting, cleanup traps, portability, ShellCheck, and Makefile conventions. Use when writing or reviewing shell scripts, CI job steps, container entrypoints, or a Makefile.
origin: local
---

# Shell Patterns

Bash scripts and Makefiles. Use when writing or reviewing `*.sh`, CI job steps, container
entrypoints, or a `Makefile`. Kubernetes Makefile targets and the deploy workflow: `/k8s-deploy`.

Shell glues commands together. When a script needs real data structures, JSON handling beyond
`jq`, or branching logic, write it in Python instead (`/python-patterns`).

## Script header

```bash
#!/usr/bin/env bash
set -euo pipefail
```

Strict mode is a floor. It does not replace checking the commands that may legitimately fail.

- `set -e` does not fire in an `if` or `while` condition, on the left of `&&` or `||`, or on a
  command substitution inside `local x=$(cmd)`, where `local` masks the exit status. Declare, then
  assign: `local x; x=$(cmd)`.
- `set -u` makes an unset variable an error. Write `${VAR:-default}` for optional ones. In bash
  before 4.4, `"${arr[@]}"` on an empty array also errors.
- `pipefail` fails a pipeline when any stage fails. `cmd | grep -q pattern` can fail falsely,
  because `grep -q` exits at the first match and `cmd` gets `SIGPIPE`.
- Handle an expected failure on purpose: `if ! cmd; then ...`.

## Quoting

- Quote every expansion: `"$var"`, `"$(cmd)"`, `"$@"`. An unquoted expansion splits on whitespace
  and expands globs.
- Hold a list of arguments in an array, not a string: `args=(--flag "$value"); cmd "${args[@]}"`.
- Use `[[ ... ]]` for tests in bash scripts. Use `[ ... ]` only in POSIX `sh`.
- End option parsing with `--` before a variable path: `rm -- "$file"`.
- Guard a destructive path against an empty variable: `rm -rf "${dir:?}/build"`.

## Input and output

- Never parse `ls`. Use a glob, or `find ... -print0` with `xargs -0` or `read -r -d ''`.
- Write `read -r` always, and `IFS=` to keep leading whitespace.
- Use `printf '%s\n' "$x"` for arbitrary data. `echo` treats `-n` and backslashes differently
  between shells.
- Parse JSON with `jq`. Never with `grep` or `sed`.
- Send errors to stderr, with the script name. Exit non-zero on failure.

## Temporary files and cleanup

```bash
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
```

- Use `mktemp`. A fixed name in `/tmp` collides between runs and invites a symlink attack.
- Set the trap before any work. An `EXIT` trap also runs when `set -e` stops the script.

## Structure

- Put the logic in functions with `local` variables, and call `main "$@"` at the bottom.
- Check dependencies first: `command -v jq >/dev/null || { echo "jq required" >&2; exit 1; }`.
- Reject unknown flags. Parse with `getopts` or a `case` loop.
- Guard every `cd`: `cd "$dir" || exit 1`. Prefer a subshell, `(cd "$dir" && cmd)`, or a tool flag
  such as `make -C` or `git -C`.
- Never pass a secret in argv, because `ps` shows it. Read it from the environment or a file. Turn
  off `set -x` around anything that handles one. See `/security-review`.

## Portability

- Use `#!/usr/bin/env bash` for bash. Use `#!/bin/sh` only when `shellcheck --shell=sh` passes.
- A script that must run on macOS meets bash 3.2. It has no `declare -A`, no `mapfile`, and no
  `${var,,}`. BSD `sed -i` needs `-i ''`, and BSD `date` has different flags from GNU `date`.

## Tooling

- Run ShellCheck in CI and fail on warnings. Disable a check on one line with a comment that says
  why. Never disable it for the whole file.
- Run `shfmt -d` in CI for formatting.
- A script with branching logic gets one runnable check: a `bats-core` test, or a `--dry-run` mode
  that CI asserts on.

## Makefiles

- Declare every non-file target in `.PHONY`.
- Indent recipes with a tab.
- Each recipe line runs in its own shell. A `cd dir` on one line does not reach the next. Chain
  with `&&`, or use `$(MAKE) -C dir` or a tool flag.
- Set the shell when a recipe uses bash features:

  ```make
  SHELL := bash
  .SHELLFLAGS := -eu -o pipefail -c
  ```

  `.SHELLFLAGS` needs GNU Make 3.82. The make that macOS ships is 3.81 and ignores it.
- Write a shell variable as `$$var` inside a recipe. A single `$` is a make variable.
- Make variables overridable with `?=`. Fail on a missing required one:
  `$(if $(ENV),,$(error ENV is required))`.
- Make each target safe to run twice. Give a destructive target a read-only sibling, such as
  `make diff` before `make apply`.
- Keep the Makefile an index of targets. Move any recipe that grows past a few lines into a script.
