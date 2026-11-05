---
name: security-incident-analysis
description: Disciplined workflow for investigating a suspected or confirmed security incident from logs/audit trails — building a central report.md with a master timeline, delegating narrow investigative threads to subagents that must independently re-verify claims against raw evidence before anything is written as fact, and converging on root cause (how), actor attribution (who), and blast radius (what). Use for "we've been compromised", "investigate this incident", "trace this attacker", "what happened here", or any multi-day forensic log investigation spanning more than a handful of findings.
triggers:
  - "security incident"
  - "we've been compromised"
  - "investigate this breach"
  - "incident investigation"
  - "trace the attacker"
  - "forensic timeline"
  - "who did this"
  - "how did they get in"
  - "root cause of this compromise"
  - "audit log investigation"
  - "credential theft investigation"
  - "lateral movement"
  - "data exfiltration investigation"
---

# Security Incident Analysis

A long-running forensic investigation is a documentation-architecture problem as much as
an investigative one. Evidence arrives out of order, across days, from flaky backends, through
many parallel subagents. Without discipline the write-up rots: a finding gets corrected in one
file and the correction never propagates; a subagent's unverified claim becomes a cited fact;
a "not yet checked" quietly becomes "clean." This skill is the discipline that prevents that.

**The investigation has three deliverables, not one**: how the attacker got in (root cause),
who/what the attacker is (actor attribution — IPs, tooling signatures, identities used), and
what was actually touched (blast radius — which systems, credentials, data). Every investigative
thread should be aimed at moving one of these three forward. A thread that produces neither
new blast-radius scope, a narrowed root-cause hypothesis, nor an attribution signal is scope
creep — flag it, don't chase it.

## Checklist (read this under pressure, details below)

- [ ] Set up `report.md` + a `findings-*.md` convention + `changelog.md` before the first
  query runs, in a **version-controlled working directory** (see "Working-directory setup"
  below).
- [ ] Nail down trigger/scope with raw evidence before theorizing root cause.
- [ ] Pick a single timezone convention and state it once; never silently convert a quoted
  raw timestamp.
- [ ] Every investigative thread: narrow scope, one subagent, explicit "no further
  delegation" instruction, writes progressively, cites raw evidence not a summary.
- [ ] Cap total concurrent subagents against the same backend (see "Concurrency bound").
- [ ] Never execute, render, or forward attacker-supplied content — decode read-only (see
  "Handling attacker-supplied content").
- [ ] Sweep backward and forward from every confirmed touchpoint; state coverage explicitly,
  three states (clean / found / not yet swept), never collapse to two.
- [ ] Keep root cause, attribution, and blast radius as three standing, explicitly-tracked
  threads — not emergent side effects of chasing visible activity.
- [ ] Run the cross-reference/re-audit pass regularly, not just once at the end.
- [ ] Log every material update (new actor/target, escalation, reversal, closed gap) as a
  `changelog.md` row — separate from, and never merged into, the master timeline.
- [ ] Check convergence criteria before declaring a thread or the investigation done.
- [ ] Hand off containment/remediation/escalation decisions explicitly — this skill
  investigates, it does not decide to rotate, isolate, or escalate on its own authority.

## Working-directory setup

Before the first query runs: if the investigation's working directory is not already a
version-controlled repository, initialize one (`git init`) and commit as you go, even if
nothing else about the investigation touches git. A multi-day investigation accumulates many
large edits across many files, often with no other backup mechanism — losing that to a bad
overwrite or a destructive edit is expensive to redo and sometimes genuinely unrecoverable
(raw evidence can scroll out of a log backend's retention before it's re-pulled). If there's
a reason git can't be used, say so explicitly and pick an alternative (a timestamped copy
directory, a different VCS) before editing starts — never proceed with zero backup by default.

## Timestamp convention

State one explicit rule at the start and hold it for the whole investigation: typically,
narrative text and summary rows use one fixed timezone (whichever the humans reading the
report think in), while every **quoted raw log line** keeps its original timestamp exactly as
logged, unconverted. Never silently convert a value inside a quote. When computing a duration
or gap between two events, convert both to the same timezone first and show the arithmetic if
it's not trivial — a wrong duration computed across a timezone boundary is a recurring, easy
mistake and undermines trust in every other number nearby once caught.

## Handling attacker-supplied content

Decoded payloads, scripts, and artifacts recovered from the investigation are **data to
inspect, never code to run**. Decode (base64/zlib/etc.) and read statically; do not execute,
evaluate, import, or otherwise hand them to an interpreter, even in a sandboxed or "just to
see what it does" spirit — this also protects against the investigation itself accidentally
causing further damage or triggering safety mechanisms that halt the work.

For any credential, key, or secret value encountered: record its metadata (name, length,
format/header, hash, mount location) in findings files, never the raw value itself. The
point of an investigation is to confirm a credential exists and was reachable, not to
reproduce it in plaintext inside a document that will itself need to be shared, stored, and
eventually cleaned up.

If decoding is blocked by a safety mechanism, that is a real, reportable limitation of the
environment — document it as such (what was attempted, what blocked it) rather than
retrying indefinitely or working around it; escalate to a human analyst outside the
environment if the content genuinely needs full decoding.

## Document architecture

Two tiers, never one undifferentiated incident report:

- **One central `report.md`.** Opens with an **actors-and-targets roster** — every person,
  IP, credential, server, service, and pod worth naming, each in one row, so a reader orients
  in under a minute before touching the timeline (template in `references/report-structure.md`).
  Then primarily a chronological **master timeline** (every confirmed event, one row, with a
  citation to the findings file that proves it) plus short pointer summaries per topic
  ("§9r: Vault credential harvest — see `findings-vault-*.md` for raw evidence"). Text-heavy
  narrative does not live here — it lives in findings files, and `report.md` points to it.
  Also carries: an attacker-identity/asset cross-reference table and an identity-correlation
  table (which actor touched which system, from where, matched across IP/fingerprint/session
  axes), and **one** status/outstanding-items table — never a separate "outstanding" list and
  a separate "next-steps status" list, which inevitably drift apart and contradict each other
  (see "Status / outstanding-items table" in `references/report-structure.md`).
- **One `changelog.md`, append-only.** `report.md` and the findings files always describe the
  *current* state of understanding — when a conclusion changes, the old text is corrected or
  replaced, not kept as history. `changelog.md` is the one place that history survives: one
  row per update to the investigation's understanding (a new actor/target confirmed, a
  conclusion escalated/refuted/corrected, a coverage gap closed), in the order it happened,
  never edited or deleted once written. See "Changelog discipline" below.
- **One `findings-<topic>.md` per investigative thread.** Named for the thread, not the date
  or the subagent that wrote it (`findings-credential-theft-mechanism.md`, not
  `findings-session3-output.md`). Contains the raw evidence: exact log lines, exact
  timestamps, exact identifiers, the query used to find them, and an explicit coverage
  statement (exactly which time ranges/hosts/filters were checked, and which were not).

**Why two tiers**: a reader needs the master timeline to understand the incident in five
minutes, and needs the findings files to audit any single claim down to its raw evidence. A
report.md padded with paragraphs of narrative serves neither reader well — it's too long to
skim and not detailed enough to audit.

**Merge discipline**: when a report.md section grows into paragraphs, extract it into a
findings file and collapse the section to a two-sentence pointer. When two findings files
cover overlapping ground (e.g. two different sweeps of the same IP), merge into the
better-fitting one and repoint every citation — don't leave two files telling slightly
different stories about the same event.

**Scaling the file layout**: a flat directory of `findings-*.md` files works fine up to a few
dozen. Past that, a reader (and every subagent) starts paying real cost just to figure out
which file already covers a topic before starting new work. If the count grows past roughly
30-40 files, move findings files into a `findings/` subdirectory grouped by investigative
theme (e.g. `findings/credential-theft/`, `findings/lateral-movement/`), and keep `report.md`
at the top level as the single entry point whose citations now include the subdirectory
path. Do the reorganization in one deliberate pass with every citation updated in the same
pass — a half-migrated layout is worse than not migrating at all.

## The master timeline is the single source of truth

Every confirmed event — new or corrected — gets a row in `report.md`'s master timeline,
in chronological order, citing the findings file that proves it. This is not optional
bookkeeping: if a finding doesn't make it into the timeline, the next person (or the next
subagent) will not know it happened and may redo the work or miss the connection to an
adjacent event.

When a new finding **escalates, reverses, or corrects** an earlier one (common — see
`references/pitfalls.md`), don't just append a new row: find every existing timeline row,
pointer-summary, and status line that described the old conclusion and update them too. A
"REFUTED" finding that still has three other sections describing it as "unconfirmed" is a bug
the next reader will trip over.

## Changelog discipline — separate the incident timeline from the investigation's own history

The master timeline and the changelog answer two different questions and must not be merged:

- **The master timeline** is ordered by *incident time* — when the attacker did something.
  It always shows the current, corrected understanding; it is not a history of how that
  understanding changed.
- **`changelog.md`** is ordered by *investigation time* — when a person or subagent updated
  what's known. It is a history, and specifically a history of *changes to the record*, not a
  second narrative of the incident. Every row is one of: a new actor or target confirmed, a
  conclusion escalated/refuted/corrected, a coverage gap closed, or a major scope change
  (a new vcluster/host/credential added to the blast radius). Routine sub-window sweeps that
  came back clean and changed nothing do not get a row — the changelog tracks what changed in
  the record, not every query that was run.

**Write strict factual prose, not provenance.** A changelog row states what is now known,
not who found it or how. "Confirmed `151.64.9.44` as a 12th attacker IP, Oct 27 WAR-file
exfiltration against `srs-groupmanager`" is correct. "Subagent 3 discovered that..." or "a
background sweep turned up..." is not — a reader of the changelog six months from now has no
use for which subagent ran which sweep, only for what changed and when. This mirrors why raw
evidence lives in findings files and not in `report.md`'s narrative: the changelog is a
different audience again, one that wants the diff of the investigation's conclusions, not the
mechanism of how any single conclusion was reached.

Template, one row per entry, newest at the bottom (append-only, true chronological log —
never reordered, never edited after the fact; a later correction to an earlier changelog
entry is itself a new row, not an edit to the old one):

```
| Date/time | Change | Findings file |
|---|---|---|
```

`Change` is one factual sentence — the new or corrected fact, stated directly, not the
activity that produced it. `Findings file` is the citation for where the full evidence lives,
exactly as everywhere else in this document. Keep rows short; this is a log, not a second
report.

## Investigation phases

1. **Establish the trigger and scope.** What was observed, when, and by whom. What systems/
   identities does that observation implicate directly. Resist the urge to theorize about
   root cause before this is nailed down with raw evidence.
2. **Reconstruct the touched-asset graph.** Every system, credential, identity, and account
   the incident evidence connects to, growing outward from the trigger. This becomes the
   blast-radius deliverable and the backbone of the master timeline.
3. **Pivot on identity, not just IP.** An IP is the weakest attribution signal (NAT, shared
   infrastructure, VPN exits all break it) — see `references/signal-taxonomy.md`. Pivot on
   tooling fingerprints, credential/cert identifiers, session/token reuse, and behavioral
   signatures (timing cadence, naming conventions, self-cleanup habits) wherever available.
4. **Sweep backward and forward from every confirmed touchpoint.** Backward: how far before
   the "start" does this actor's signature appear — most incidents are discovered well after
   first contact. Forward: is activity still occurring, right now, at the moment of writing.
   Both directions need an explicit coverage statement (date range checked, date range not).
5. **Chase root cause as its own thread, not a byproduct.** "How did the initial credential/
   access get obtained" is usually the hardest and most valuable open question, and it is
   very easy to let an investigation wander off into cataloguing visible attacker activity
   without ever circling back to it. Keep it as a standing, explicitly-named open item until
   solved or until every plausible mechanism has been checked and ruled out with evidence.
6. **Validate before closing.** Before calling a thread done, re-run the step in
   "Verification cadence" below.

## Dispatching subagents

Launch one subagent per narrow, well-scoped question — a specific IP, a specific time window,
a specific hypothesis — not one subagent per vague topic. A subagent's prompt should include:
the specific question, the exact data source/query pattern to start from, the discipline
rules below, and which findings file to write into.

**Never let a subagent write a permanent claim it has not itself verified against raw
evidence.** A subagent that reports "likely clean" based on summarizing a prior pass, without
re-running the underlying query itself, has not verified anything — treat its output as a
hypothesis, not a finding, until something re-runs the actual check.

**Anti-overspawn rule — this is the single most common way to lose the whole investigation
to self-inflicted backend load.** Tell every subagent explicitly: *do not spawn further
subagents, forks, or delegate any part of this task.* A background-log backend (Loki,
Elasticsearch, Splunk, whatever) can be overwhelmed by a handful of agents retrying
aggressively in parallel; a dozen agents each spawning their own sub-sweeps turns one slow
backend into a total outage that then gets misreported as "the backend is down" by every
agent simultaneously. If you need parallelism, launch a bounded, known number of top-level
subagents from the orchestrating session yourself — never let a subagent decide to fan out
further on its own. If a prior task's subagents are still running when you notice this
pattern, stop them before launching more (list running tasks, kill anything not making
distinguishable progress).

**Concurrency bound.** Pick a small explicit ceiling (a handful, not dozens) for how many
subagents may be concurrently active against the same log/audit backend at any one time, and
hold to it regardless of how many investigative threads are open. If more threads are ready
to run than the ceiling allows, queue them — launch the next batch only once an earlier batch
reports back, rather than firing everything at once. The ceiling exists because the backend's
real capacity is usually unknown until it's exceeded, and finding out by exceeding it costs
the whole investigation its data source, not just the thread that caused it.

**Progressive-update requirement for long sweeps.** Any subagent doing a sweep that could span
many sub-windows (and therefore many potential backend hiccups) must write its findings
incrementally — after each completed sub-range, not only at the very end. If the task is
interrupted by a real outage or a session/auth failure, the findings file should already
reflect real partial progress, with an explicit "still unswept: X" list, rather than nothing.

**Retry discipline.** A single failed query against a flaky backend is normal; narrow the
window and retry 3-5 times before concluding anything. Only treat it as a genuine outage once
several *differently-shaped* queries fail the same way (a cost-driven timeout on a huge
unfiltered query is not the same signal as a trivial query also failing). Never widen a time
window to "get past" a timeout — that increases cost and makes it worse; narrow instead.

## Verification cadence — cross-reference and re-audit, repeatedly

Treat `report.md` as a living claim that drifts out of sync with its own evidence as findings
get corrected. At regular intervals (and always before considering the investigation
converged), run a dedicated audit pass: for every claim in `report.md` that cites a findings
file, re-open that file and confirm the claim still matches its *current* content, not the
content at the time it was first written. Split this audit across a small number of
subagents by section range (not by file) so each one can hold the full context of a coherent
part of the timeline. Look specifically for:

- A conclusion that a findings file has since corrected, reversed, or escalated.
- A citation to a findings file that no longer exists, was renamed, or was merged elsewhere.
- Numbers (counts, timestamps, byte sizes) that don't match between the summary and the
  source — these drift silently when a finding is updated but its summary isn't.
- Two sections of `report.md` itself disagreeing with each other about the same event (one
  updated after a correction, the other not).
- A status/outstanding-items list that still says "not completed" for something another
  section already marks "done."

Fix every discrepancy found — don't just log it. This pass is cheap relative to the cost of
someone acting on a stale conclusion three sections later.

## Convergence criteria

An investigative thread is done, not abandoned, when one of these holds: the question it was
scoped to answer has a raw-evidence-backed verdict (found, refuted, or confirmed-clean with
stated coverage); or every plausible mechanism has been checked and the thread is explicitly
recorded as unresolved with a stated reason (genuine outage, access the investigation doesn't
have, needs a human to answer). "We stopped looking" and "we found nothing because it isn't
there" are different outcomes — the report must say which one happened for every open
question, not just the ones that got solved.

The investigation as a whole is ready to report, not necessarily finished, when: the
touched-asset graph has stopped growing across a full backward+forward sweep pass; the
cross-reference audit pass (above) finds zero new discrepancies; and for root cause/
attribution/blast radius specifically, each one is either answered or explicitly named as the
single most important open question — never silently absent. A root cause that remains
unknown after exhausting plausible mechanisms is a valid, reportable conclusion; a root cause
nobody checked is not.

## Containment and escalation hand-off

This skill investigates; it does not decide what to do about what it finds. Credential
rotation, host isolation, network containment, and law-enforcement/legal escalation are
decisions for the humans who own the affected systems, not actions to take unilaterally
mid-investigation (an exception: if the user has explicitly authorized a specific
containment action, such as a credential rotation, as part of this engagement — then do it,
and log it in the report like any other event).

Keep a standing, visible line item for anything that needs a human decision rather than more
investigation: whether discovered activity is authorized (an internal red-team/pentest
exercise, a sanctioned audit) rather than hostile; whether and when to rotate a specific
credential; whether a finding's severity warrants notifying a party outside the investigation
team. Flag these the moment they come up — don't let them wait at the bottom of an
outstanding-items list where they can be mistaken for routine follow-up work.

## Cross-correlating access signals

Every confirmed touchpoint carries several independent identity axes at once — source IP,
SSH key fingerprint, TLS/client-cert fingerprint, session or token identifier, user-agent or
tooling fingerprint. Treat each axis as a separate search key and re-run the search for every
one of them across every log source the moment any single axis is confirmed, not just the
axis that happened to surface it first. A host reached by SSH key fingerprint `X` and a
separate API call authenticated with cert fingerprint `Y` look unrelated until something
confirms the same source IP, the same timing cadence, or the same tooling signature links
them — and that link is often the only way to connect a credential-theft thread to a
lateral-movement thread that otherwise look like two unrelated incidents.

Keep a running identity-correlation table (an extension of the asset cross-reference table in
`references/report-structure.md`) with one row per confirmed touchpoint and one column per
axis — IP, key/cert fingerprint, session/token ID, host, timestamp — so a match on any single
column is visible immediately rather than requiring re-reading every findings file. When a
new touchpoint is confirmed, check it against every existing row on every axis before treating
it as a new, unrelated actor.

**SSH access specifically** needs its own pass, separate from API/web-layer signals: pull the
actual key fingerprint (not just the source IP) for every login across every host in scope,
and cross-reference fingerprints against each other before trusting source IP alone — the
same key reused across hosts is strong evidence of the same actor even when the source IP
differs (the connection may be relayed, NAT'd, or made from a different pivot point each
time), while two different keys from the same IP are not automatically the same actor (shared
infrastructure, a relay's own node IP, or coincidental reuse — see `references/pitfalls.md`).
Conversely, a login's absence of failed attempts before success is itself a signal (see
`references/signal-taxonomy.md`, baseline/timing) worth checking alongside the fingerprint,
since prior knowledge of a credential and possession of a matching key are different claims
that need separate confirmation.

**Search outward from every confirmed axis value, not just the one under current
investigation**: once an IP, fingerprint, or session ID is confirmed attacker-controlled,
immediately sweep every other log source for that exact value, not just the one log source
where it was found — a cert fingerprint confirmed in an API audit log should also be checked
against SSH logs, ingress logs, and any other authentication surface in scope, because an
actor who has one stolen credential frequently has or acquires others.

## Write evidence, not prose about evidence

A forensic investigation generates far more data than any paragraph can hold without either
drowning the reader or quietly dropping detail. Default to the structured form, not prose,
whenever more than one of something is being described:

- **A sequence of events, a set of hosts, a set of credentials, a comparison of before/after
  state** → a table, one row per item. If you catch yourself writing "first X happened, then
  Y happened, then Z" as a sentence, that's three table rows wearing a paragraph as a
  disguise.
- **A mechanism with hops** — a request passing through multiple systems, a pivot chain, an
  auth boundary being crossed — → a diagram showing the actual path, labeled at each hop with
  what changes (identity, protocol, network segment). A paragraph describing five hops in
  sequence makes the reader reconstruct the diagram in their head; draw it instead.
- **The raw evidence itself** → quote the actual log line, the actual query result, the
  actual decoded payload, verbatim. Never paraphrase a timestamp, an IP, a status code, or a
  field value into prose — a paraphrase is a second-hand claim that can drift from the
  original and cannot be independently re-checked the way a verbatim quote can.

**Prose earns its place for exactly one job: saying *why* something matters, not *how* it
happened.** The *how* is the raw evidence — the query, the log line, the diagram of the
request path. The *why* is the one or two sentences that tell the reader what the evidence
means for root cause, attribution, or blast radius, and what to do differently because of it.
A findings file that is 90% quoted raw log lines plus tables, with short connecting sentences
that each state a conclusion rather than re-describe the quote above it, is the target shape —
not a narrative that walks the reader through the investigation step by step.

Test before writing a paragraph: if what you're about to write has two or more items sharing
the same few facts (two IPs with a time and a verdict, three hosts with a status each), it's
a table. If it names the actual evidence (a timestamp, a field, a value), it should be a
verbatim quote, not a description of the evidence. If it does neither, it's narration, and
narration earns its place only by stating what the evidence means, not what the evidence is.

## Tightening the prose

Once the investigation stabilizes, run a prose-tightening pass over the findings files
(never over raw evidence — code blocks, log lines, numbers, identifiers are read-only).
Forensic writing earns its length through evidence density; cut filler and restatement, never
a caveat, a number, an "unresolved" qualifier, or a cross-reference. If a file has no slack,
leave it alone — don't edit a lean file just to have made an edit.

## Common pitfalls, generalized

See `references/pitfalls.md` for the full catalog with the reasoning behind each. The
short version: wrong-pivot-point searches (searching for an actor's real-world identifier
in a layer where it's been translated away — NAT, proxying, session re-authentication —
and concluding absence of evidence); text-filter bugs that produce a guaranteed empty
result dressed up as a clean sweep; rounding "not yet checked" up to "clean" under time
pressure; an unverified subagent claim becoming a cited fact; a correction in one file that
never propagates to the sections that quoted the old conclusion; fabricated-looking precise
numbers that don't trace to any actual query result.

## Signal taxonomy

See `references/signal-taxonomy.md` for broad categories of signal to search for across an
incident — identity/credential signals, network/pivot signals, persistence signals,
exfiltration signals, and baseline/timing signals — with the reasoning for why each matters
and what false-positive/false-negative traps each is prone to. Deliberately kept
system-agnostic: adapt the category, not the specific query, to whatever log/audit backend
the investigation actually has.

## Report structure templates

See `references/report-structure.md` for the master-timeline row format, the findings-file
template (including the mandatory coverage statement), and the attacker-identity/asset
cross-reference table format.
