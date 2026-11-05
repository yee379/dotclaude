# Signal taxonomy

Broad categories of signal worth hunting for in any log-based incident investigation,
system-agnostic. Adapt the specific query/field names to whatever log or audit backend is
actually available — the categories and the reasoning transfer across stacks.

## Identity and credential signals

**What to look for**: use of a credential, token, certificate, or session outside its normal
pattern — a new source for a known identity, a known identity doing something it's never
done before, or an identity that shouldn't exist at all (an anonymous/unauthenticated caller
reaching something that should require auth).

**Why it matters**: this is usually the most direct evidence of compromise, because a
credential is binary — either it was presented or it wasn't. It's also usually the fastest
path to root cause: if you can determine *which* credential was the first one stolen and
*how*, you've answered the central question.

**Traps**:
- A privileged credential often lets a caller **impersonate** another identity. If the
  platform supports this, the audit trail typically has two separate fields — who
  authenticated, and who they claimed to be. Searching only one of these misses half the
  picture, and summarizing "acting as X" without separately confirming "authenticated as Y"
  will misattribute every impersonated action.
- A credential that is architecturally shared (a bootstrap/root identity, a service
  account meant to be used by many callers) will show heavy legitimate traffic that looks
  structurally identical to misuse — the only way to separate them is by source, by what
  specifically was requested, and by whether the request pattern matches known-benign
  automation.
- "This credential was never used before the incident window" needs an actual backward
  sweep, not an assumption — do the sweep, and state its coverage explicitly.

## Network and pivot signals

**What to look for**: connections that don't match the caller's apparent origin — a resource
reached from an unexpected network path, a relay/proxy mechanism (an open URL-fetcher, a
reverse-shell primitive, a pivot through an already-compromised host) used to reach a second
target, traffic that necessarily passed through a translation layer (NAT, a service mesh
sidecar, a container network) between the real source and what the log actually records.

**Why it matters**: pivoting is how a single foothold becomes a multi-system incident, and
the translation layer is exactly where naive searches go wrong (see Traps). Mapping every
pivot hop is required to get blast radius right.

**Traps — this is the single highest-value thing to get right**:
- **Never search for the real actor's identifier at a layer where it has been translated
  away.** If traffic passes through network address translation, a reverse proxy, or any
  re-authentication boundary, the log at that layer will show the translated identity/address,
  not the original one. Searching for the original and finding nothing is not evidence of
  absence — it's evidence you searched the wrong field. Identify the correct translated
  value first (the proxy's own IP, the service account the proxy re-authenticates as, etc.),
  then search for that.
- A relay/pivot mechanism (anything that opens a raw connection from inside an already-reached
  system out to a new target) usually only logs the *command that opened the connection*, not
  the bytes that flowed through it afterward. Don't expect to recover the content of a relayed
  session from the audit trail alone — say so explicitly rather than guessing.
- Two different-looking "targets" reached via a relay may turn out to be the same literal
  target reached at two different times by two different names (hostname vs. IP, two near-
  identical IPs) — resolve the identity before treating them as separate findings.

## Persistence and foothold signals

**What to look for**: anything the actor planted to survive beyond the initial access —
a web shell, a scheduled task, a new credential/key added to an existing identity, a
modified config that re-grants access. Also: multiple, independently-discovered footholds
on the same resource (an actor re-exploiting the same vulnerability a second time,
unaware of or distinct from their own first attempt).

**Why it matters**: persistence mechanisms are often the easiest things to find (they tend
to be noisy by nature) and the easiest to definitively attribute, but it's tempting to
assume a persistence mechanism is *the* access vector rather than *a* consequence of it —
always separately verify whether the foothold could plausibly explain how the *original*
privileged access was obtained, or whether it's downstream of that access and therefore not
the root cause.

**Traps**:
- Correlation (the same session, the same few minutes, the same actor fingerprint) across
  two capabilities is not the same as causation. Two tools used by the same actor in the
  same window can be two separately-wielded capabilities with no pipeline between them —
  state the distinction explicitly rather than assuming the more dramatic one caused the
  less dramatic one, or vice versa.
- A planted foothold's own isolation boundary (what filesystem/network/credential scope it
  actually has access to) needs to be checked directly, not assumed from where it was
  planted — a foothold on one system does not imply access to an adjacent system just
  because they share infrastructure.

## Exfiltration and data-access signals

**What to look for**: successful reads of sensitive data stores, not just the credential
theft or login events that enabled them. A credential-harvest event and the actual
downstream use of that credential against a data store are two separate things that need
two separate confirmations — do not assume the second happened just because the first did,
and do not assume it didn't without checking.

**Why it matters**: "what was actually taken" is usually the most consequential of the
three deliverables (root cause / who / what) for response purposes, and it's the one most
likely to be underestimated if the investigation stops at "credential was harvested" without
following through to "and here's everywhere that credential was then used."

**Traps**:
- A reconnaissance/enumeration call (listing what's available) and an actual data-read call
  look structurally similar in many APIs — confirm which one actually happened from the
  specific verb/method and response size, not just the presence of a request.
- An actor may chain discovered credentials automatically (reading one secret that itself
  contains a second credential, then using that one) — if you find this pattern once, assume
  it may recur and check whether later activity shows a third-order chain.
- The absence of an audit trail for a given action does not mean the action didn't happen —
  some architectures legitimately don't log certain operations (a read via an already-open
  connection, a silent volume mount, a cached credential). Say "unloggable by design" rather
  than "no evidence it happened" when that's actually the case.

## Baseline, timing, and behavioral signals

**What to look for**: deviation from a system or identity's normal behavior — a login with
zero failed attempts where brute-forcing would normally show many (implying prior knowledge
of the credential, not guessing), a rate-limited/paced automation signature (fixed delays
between actions, suggesting tooling rather than a human), self-cleaning or short-lived
artifacts, naming conventions or tooling fingerprints (user-agent strings, client-library
versions, comment style in injected scripts) that recur across otherwise-unrelated events
and tie them to the same actor.

**Why it matters**: when direct identity evidence runs out, behavioral fingerprinting is
often the only way to link separate incidents/IPs/sessions to a single actor, and it's
usually the strongest available signal for distinguishing "this is the same campaign" from
"this is coincidental, unrelated noise sharing infrastructure" (e.g. a reused VPN exit node
that was legitimately used once before, unrelated to anything that happened later from the
same address).

**Traps**:
- A single isolated touch, followed by a long silence, then a completely different
  behavioral pattern from the same source, is the classic signature of coincidental shared
  infrastructure, not sustained presence — don't treat every appearance of a "known" IP as
  the same actor without checking whether the behavior around it actually matches.
- Background/automated system traffic (routine health checks, periodic reconciliation jobs,
  monitoring agents) can be architecturally identical in shape to the thing you're hunting
  for. Anchor searches on the most specific available signal (a specific identity, a specific
  known-bad fingerprint) rather than a loose pattern that also matches routine noise — a
  loose filter will drown the real signal in volume.
