---
name: s3df
description: Use the S3DF `s3df` command-line tool — load it, sign in, get tokens, run kubectl on a vcluster or on the host cluster sdf-k8s01, use Vault, and read its errors. Covers the Cogito agent shell, where `s3df` is a wrapper and the host's oidc-agent is shared. Use when a task needs S3DF Kubernetes, Vault, a Dex token, or a Kerberos ticket, when a command prints "s3df", "oidc-agent", "no valid id-token" or "run: s3df ... login", or when someone asks how to load or use the s3df CLI.
origin: local
---

# s3df

`s3df` is S3DF's command-line tool for signing in with Dex and using that sign-in. Every login lives
in `oidc-agent` on the node, never in a file. Commands that need a token get it from there.

The tool's own help is the reference. This skill covers what the help does not: how to reach the
tool, which form to use, how an agent stays out of an interactive login, and the agent-shell
specifics.

```bash
s3df help                 # every command
s3df help kubectl         # one command's options and environment
```

## Load it

**Only outside a Cogito agent shell.** On an S3DF node, from a normal shell:

```bash
module load s3df-cli                    # puts /sdf/sw/s3df-cli/bin on PATH
module load kubectl s3df-cli            # with kubectl, for s3df kubectl
```

Where modules are not set up, `export PATH="$PATH:/sdf/sw/s3df-cli/bin"` does the same. Check it
with `s3df version`.

**In a Cogito agent shell, do neither.** `s3df` is already on PATH as Cogito's wrapper, and both
forms above put `/sdf/sw/s3df-cli/bin` ahead of it, which is the one thing the next section says
never to run. Measured in a Claude Code harness:

```bash
$ zsh -c 'module load s3df-cli; command -v s3df'
/sdf/sw/s3df-cli/bin/s3df                 # the wrapper is now shadowed
$ zsh -c 'module load s3df-cli; s3df login --status'
No oidc-agent session on this node.       # plain `s3df login --status` reports the real session
```

`module load kubectl` and `module load vault` are fine there — only `s3df-cli` collides.

## Inside a Cogito agent shell

A Cogito harness (Claude Code, Codex, OpenCode) runs in an Apptainer image with its own user and
mount namespace. The image has no `apptainer` and no oidc-agent of its own. Cogito binds a wrapper
at `/usr/local/bin/s3df`. The wrapper:

- puts Cogito's oidc-client bundle (`/usr/local/lib/cogito/oidc/bin`) first on PATH, so the tool
  talks to the node's agent socket in `/tmp/s3df-oidc-agent-<uid>/`;
- hides the oidc-agent image, so the tool runs in its native mode;
- refuses to run when no agent answers, because a session must not start a second agent;
- adds a `keyctl` for `s3df vault`, from `/sdf/sw/s3df-cli/lib/keyutils/bin`. **That alone does not
  make `s3df vault` work**: the binary is only the first of two requirements, and the second is
  possession — see "Keyring possession".

The harness's zsh also has `module` (Lmod, bound in by Cogito), so `module load vault` puts the
`vault` CLI on PATH. `bash` and `sh` have no `module`.

Rules for an agent in that shell:

- Run plain `s3df`, the wrapper on PATH. Never call `/sdf/sw/s3df-cli/bin/s3df` by its full path:
  it finds no agent there and fails with `no oidc-agent on this machine`.
- No SSH to `127.0.0.1` is needed for `s3df`. Only `s3df proxy serve` refuses to start in a user
  namespace.
- Set `S3DF_INTERACTIVE=never` on every command. A login needs a person, and the shell has none.
- When a command says a login is needed, stop and give the user the exact command it printed. They
  run it in their own terminal on the node, and the session is then shared with yours.

A plain `kubectl` or a script that reads `KUBECONFIG` runs the tool through the kubeconfig's exec
step, not through the wrapper. Give it the wrapper's environment:

```bash
PATH=/usr/local/lib/cogito/oidc/bin:$PATH \
S3DF_OIDC_AGENT_SIF=/nonexistent/oidc-agent.sif \
S3DF_INTERACTIVE=never \
KUBECONFIG=$HOME/.config/s3df/kubeconfig \
  kubectl --context=sdf-k8s01 get ns
```

Never point a `kubectl` shim at `s3df kubectl`: `s3df kubectl` runs `kubectl` from PATH, so the
shim calls itself for ever.

## Sign in

`s3df auth login|status|logout|token` group these, as `gh auth` does, and run the commands below
with every argument unchanged: `s3df auth status` is `s3df login --status`, and `s3df auth token` is
`s3df token`. Both forms work. Messages name the short forms.

| Command | What it does |
|---|---|
| `s3df login` | Prod Dex session in the node's oidc-agent. Reuses a live one |
| `s3df login --force` | Signs in again, replacing the session. Needed after a session predates an audience it now needs |
| `s3df login --dev` | The same for dex-dev, in its own session. Combines with `--force`, `--status`, `--qr` |
| `s3df login --status [--dev]` | Who is signed in, until when, the vclusters the session holds, and the Vault token for `VAULT_ADDR` |
| `s3df login --qr` | Also prints the sign-in link as a QR code, for a phone |
| `s3df logout [--dev]` | Ends the Vault login, then the session |

**How a sign-in goes.** The command prints `Sign in: <link>` and waits at `Code:`. The person opens
the link on any device, signs in, and pastes the code Dex shows. Only this login can redeem that
code. The prompt gives up after 5 minutes (`S3DF_CODE_TIMEOUT`, in seconds); run the command again
for a new link. Never paste a code from a sign-in that this terminal did not start.

**Sign-in method.**

| Method | How | Note |
|---|---|---|
| `oob`, the default | Link, sign in, paste the code | Works from any network |
| `device` | A link with the code filled in; approve it in the browser and the command finishes by itself | Dex accepts device codes from SLAC networks only. Off-site the login switches to `oob` by itself |

`--method=device|oob` picks one. Without it a login uses `S3DF_LOGIN_METHOD`, else the method of the
last login (`~/.config/s3df/login-method`), else `oob`. The logins that `s3df kubectl`, `s3df token`
and `s3df vault` start follow the same order.

**What a session is.**

- One oidc-agent per user per machine. Each machine needs its own login, and every shell of that
  user on the machine shares it.
- The refresh token stays in the agent's memory; no token file is written.
- A session lasts at most 8 hours, then commands say `your sign-in has ended; run: s3df login
  [--dev]`.
- Prod and dev are separate sessions, as is each `S3DF_CLIENT_ID`.
- Slurm jobs cannot reach the agent. A job needs a token handed to it, or `s3df token --krb5
  --dev`.
- `s3df login` asks Dex for the audiences its applications need, such as `vault`, at sign-in. A
  session from before an application was added lacks it, and a refresh cannot add it: run
  `s3df login --force` once.

**Switching accounts.** A forced login must sign in as the session's own account, or it stops with
`this login signed in as <email>, but this node's session is <email>`. Run `s3df logout` first.

## Tokens

| Command | Prints |
|---|---|
| `s3df token [--dev]` | A Dex token for the S3DF gateway (audience `s3df` alone) |
| `s3df token --dev --audience vault` | A token for one application's own login |
| `s3df token --krb5 --dev` | An authnz-dev token for your Kerberos ticket, with no browser |
| `s3df token vault [--dev]` | The stored Vault token, logging in first when needed |

Never print a token into a transcript, a log or a command line. Capture it and print claims only:

```bash
t=$(s3df token 2>/dev/null) && printf '%s' "${t#*.}" | cut -d. -f1 | base64 -d 2>/dev/null | jq '{iss, aud, email, exp}'
unset t
```

Send one without putting it on a command line:

```bash
s3df token | sed 's/^/Authorization: Bearer /' | curl -H @- https://...
```

## kubectl

`s3df kubectl` runs kubectl with the tool's own kubeconfig, `~/.config/s3df/kubeconfig`. The
kubeconfig holds no token. Its users run `s3df token kubectl`, which sends the token only to the
right server.

| Target | Log in | One command |
|---|---|---|
| A vcluster | `s3df kubectl login --vcluster NAME` | `s3df kubectl --vcluster=NAME get pods` |
| Several vclusters | `s3df kubectl login --vcluster a --vcluster b` | — |
| A dev vcluster | `s3df kubectl login --vcluster NAME --dev` | `s3df kubectl --vcluster=NAME --dev get pods` |
| The host cluster | `s3df kubectl login --cluster sdf-k8s01` | `s3df kubectl --cluster=sdf-k8s01 get nodes` |
| The current context | — | `s3df kubectl get pods` |

**What `s3df kubectl login` does.**

1. Asks Dex, before any sign-in, whether the `s3df` client may ask for each vcluster's audience. A
   refused one stops the login with `vcluster NAME does not accept s3df kubectl logins`, and the
   session is unchanged. Keep using that vcluster's gangway kubeconfig.
2. Signs in again with those audiences plus every vcluster the session already holds, so a new
   vcluster adds to the session instead of replacing it. When the session already holds every one
   named, it signs in to nothing and says `Already logged in for NAME`; `--force` signs in anyway.
3. Writes a cluster, user and context for each into `~/.config/s3df/kubeconfig`, named `NAME`, or
   `NAME@dev` with `--dev`. The last one named becomes the current context.

It takes `--method=device|oob` as `s3df login` does. A plain `s3df login` or `s3df login --force`
drops the session's vclusters, and the next `s3df kubectl` call for one signs in again.

**The run form.** `s3df kubectl --vcluster=NAME <kubectl args>` writes the entries when they are
missing, gets the token before kubectl starts, and returns kubectl's exit status unchanged. At a
terminal it runs the login it needs first; without one, such as with a piped stdin or
`S3DF_INTERACTIVE=never`, it stops and prints the login command.

**Contexts.** Without `--vcluster` or `--cluster`, `s3df kubectl` runs on the current context.
`s3df kubectl config` is `kubectl config` on the same file and never needs a token:

```bash
s3df kubectl config get-contexts           # what you have used; * marks the current one
s3df kubectl config use-context sage-dev   # switch
s3df kubectl --context sage get pods       # one command elsewhere, without switching
```

Switching changes only `~/.config/s3df/kubeconfig`. Your own `~/.kube/config` is untouched.

**The host cluster.** `sdf-k8s01` has a session of its own, as Dex client `s3df-sdf-k8s01`:

- It signs in with a pasted code only. `--method=device` and `--dev` are refused.
- `--vcluster` cannot be named in the same login.
- Its token goes only to `https://sdfk8sm.sdf.slac.stanford.edu:6443`, checked against the
  cluster's own CA, which the tool ships. It carries no `groups` claim.
- End that session with `S3DF_CLIENT_ID=s3df-sdf-k8s01 s3df logout`.

**Your own kubeconfig.** `s3df kubectl login --vcluster NAME --into ~/.kube/config` also merges the
entries into that file and keeps its current context. It refuses a file that holds a user, context
or cluster of the same name from another tool, such as gangway, and prints the `kubectl config
delete-*` command to run. Then:

```bash
KUBECONFIG=~/.kube/config kubectl --context NAME get pods
```

**Other tools.** k9s, helm and client libraries read the same file:
`KUBECONFIG=~/.config/s3df/kubeconfig:~/.kube/config k9s --context NAME`. Log in before starting a
full-screen tool, because its exec step cannot show a sign-in prompt.

**What reaches kubectl.** Every argument, in order, except `login` as the first word and the
tool's own `--vcluster`, `--cluster` and `--dev`. It drops kubectl's `--kubeconfig`, `--user`,
`--server`, `--token`, `--username`, `--password`, `--certificate-authority`, `--tls-server-name`,
`--client-certificate`, `--client-key` and `--insecure-skip-tls-verify`, and with `--vcluster` also
`--context`, naming each on stderr. Everything after a bare `--` passes unchanged:
`s3df kubectl --vcluster=x exec pod -- sh`.

**Tab completion.** `source <(s3df completion bash)`, or `zsh`. `s3df kubectl` then completes as
kubectl does, without ever starting a login.

Details: `docs/KUBECTL.md` in `slaclab/k8s-auth`, including its "When kubectl fails" table.

## Vault

```bash
s3df vault login                 # log the vault CLI in with your s3df session
s3df vault kv get secret/<path>  # run vault with the stored token
s3df login --status              # includes who the Vault token is for and its policies
s3df vault logout
```

- `VAULT_ADDR` defaults to `https://vault.slac.stanford.edu`. Without `--dev` the token goes to
  prod Vault only.
- The token lives in the kernel keyring, never in `~/.vault-token`. Using it needs *possession*:
  the key must hang off the process's own session keyring. Being the same user is not enough,
  because the key grants the user view only. See "Keyring possession" below.
- Vault 1.12 or later is needed: `/sdf/sw/package/vault/1.19.2/bin`.
- `s3df vault` passes every other argument to vault. `s3df vault -- login -method=oidc` reaches
  vault's own `login`.

Details: `docs/VAULT.md` in `slaclab/k8s-auth`.

### Keyring possession

`s3df vault` and `s3df proxy` keep their keys in the user keyring `@u`. The kernel lets a process
use such a key only when it reaches `@u` through its own session keyring `@s`. A login shell gets
that link from `pam_keyinit`. A process started from a session that has since ended does not: its
`@s` is revoked, and every `s3df vault` command fails with `keyctl_set_timeout: Permission denied`.

Check it without reading any key:

```bash
python3 -c 'import ctypes;print(ctypes.CDLL("libkeyutils.so.1").keyctl_get_keyring_ID(-3,0))'
```

A positive number is a live session keyring. `-1` means it is revoked or missing, and `s3df vault`
cannot work in that process.

- **In a Cogito agent shell:** a host image from `0.24.0-host10-keyring351` on joins a fresh
  session keyring with `@u` linked before it starts the host, so every session it starts inherits
  possession. A harness cannot read its host's image tag, so the check above is the test: `-1`
  means the session's host predates the fix, or the session was adopted across a restart and kept
  its old container. Tell the user to start a new session after the host restarts; nothing inside
  the session can repair the keyring of processes that are already running.
- **Elsewhere:** a fresh login shell on the node has a good `@s`. A shell under `nohup`, `setsid`
  or a detached `tmux` started from a login that has since ended may not.
- A missing `keyctl` binary gives a different error, `keyctl is not installed on this node`, from
  the token helper. Adding `keyctl` does not fix a revoked `@s`.

### When `s3df vault` cannot work: the exchange by hand

A revoked `@s` cannot be repaired from inside the session, so on an older host image `s3df vault`
is unusable until the host restarts. The exchange it performs is still available, because the part
that breaks is only where the Vault token is **kept**. Keep it in a shell variable, never in a file:

```bash
export PATH="/sdf/sw/package/vault/1.19.2/bin:$PATH" VAULT_ADDR=https://vault.slac.stanford.edu
vt=$(s3df token --audience vault \
  | VAULT_CONFIG_PATH=/dev/null vault write -field=token auth/dex-jwt/login role=s3df-cli jwt=-)
VAULT_TOKEN=$vt VAULT_CONFIG_PATH=/dev/null vault kv get -field=<property> secret/<path> | <consumer>
VAULT_TOKEN=$vt VAULT_CONFIG_PATH=/dev/null vault token revoke -self
unset vt
```

**Nothing here widens access.** It is the same request `s3df-vault` makes — `auth/dex-jwt` with
role `s3df-cli`, from the same oidc-agent session — so the Vault policies are whatever that role
grants, and Vault's audit log attributes every read to the same account. `s3df login --status`
reports those policies.

**What it costs**, and why it is the fallback rather than the method:

- The Dex token goes straight from `s3df token` into `vault write` over a pipe, and the Vault
  token lives only in the shell variable and the environment of each `vault` it is passed to. No
  token is written to a file, and none may be: never redirect either one to disk.
- `VAULT_CONFIG_PATH=/dev/null` skips `~/.vault`'s token helper, which is what fails, so nothing
  stores the token. Revoke it with `vault token revoke -self` before `unset`; otherwise it stays
  valid until its lease ends.
- A secret value must never reach a command line, a transcript or a log. `-field=` prints one
  property; pipe it to the program that needs it rather than printing it.

Prefer a restarted host. Use this when a task cannot wait for one.

## When it fails

| Message | Meaning | Do |
|---|---|---|
| `no oidc-agent on this machine` | The tool found no agent tooling | In a Cogito shell, run `s3df` from PATH, not the full path. Elsewhere, use an S3DF node |
| `s3df: no oidc-agent answers in /tmp/s3df-oidc-agent-<uid>` | Cogito's wrapper found no agent on the node | The user runs `s3df login` in their own terminal on the node |
| `your sign-in has ended; run: s3df login [--dev]` | The session is over 8 hours old, or was revoked | The user runs the command it prints |
| `this session's login did not ask for <audience>; run: ...` | The session lacks that vcluster, host cluster or application | The user runs the command it prints |
| `kubectl would send this token to <server>, not <endpoint>` | A kubeconfig entry or flag names another server | `s3df kubectl login --vcluster NAME` restores the entry |
| `missing required tool: kubectl` | kubectl is not on PATH | `module load kubectl` |
| `error: You must be logged in to the server (Unauthorized)` after `--dev` | No vcluster accepts dev tokens | Leave out `--dev` |
| `The connection to the server localhost:8080 was refused` from plain kubectl | No kubeconfig selected | Use `s3df kubectl`, or set `KUBECONFIG` as above |
| `keyctl_set_timeout: Permission denied` from `s3df vault` | The process's session keyring is revoked, so it does not possess the Vault key | See "Keyring possession". In Cogito, the host needs restarting onto a newer image |
| `keyctl is not installed on this node` from `vault` or the token helper | No `keyctl` on PATH | In a Cogito shell, run `s3df vault`, not `vault` directly; the wrapper adds `keyctl` |
| `Lmod has detected the following error: Unable to find: "lua"` | Lmod's message for **any** unknown module name; it is not about Lua | Check the module name with `module avail <word>`. The CLI is `s3df-cli`, not `s3df` |

## Where the source is

- Tool: `s3df-cli/` in `slaclab/k8s-auth`, installed to `/sdf/sw/s3df-cli`. `cat
  /sdf/sw/s3df-cli/REVISION` names the installed commit.
- User docs: `docs/KUBECTL.md`, `docs/VAULT.md`, `docs/TOKENS.md` in the same repository.
- Cogito's wrapper: `/usr/local/bin/s3df` inside a harness, from Cogito TODO #351.
