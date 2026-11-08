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
- [ ] For every confirmed access/credential/exposure, assume it was already true before its
  first sighting and remains true after its last sighting until a specific closing event is
  confirmed (rotation, revocation, rebuild) — state the inferred interval, not just the
  observed instants (see "Temporal inference").
- [ ] Keep root cause, attribution, and blast radius as three standing, explicitly-tracked
  threads — not emergent side effects of chasing visible activity.
- [ ] Run the cross-reference/re-audit pass regularly, not just once at the end.
- [ ] Commit every material update as its own git commit, then log it (new actor/target,
  escalation, reversal, closed gap) as a `changelog.md` row citing that commit's short hash —
  separate from, and never merged into, the master timeline.
- [ ] Verified means independently re-checked against raw evidence by whoever wrote it down —
  that's the baseline for every fact, not something to flag; flag the opposite instead (a claim
  *not* independently checked this pass) and never decorate a timeline row or findings-file
  body with process language ("CORRECTED", "Reframed", "NEW FINDING") — that belongs in
  `changelog.md` or a file's own "Corrections" subsection, not the main body.
- [ ] Check convergence criteria before declaring a thread or the investigation done.
- [ ] Hand off containment/remediation/escalation decisions explicitly — this skill
  investigates, it does not decide to rotate, isolate, or escalate on its own authority.

## Working-directory setup

Before the first query runs: if the investigation's working directory is not already a
version-controlled repository, initialize one (`git init`), even if nothing else about the
investigation touches git. A multi-day investigation accumulates many large edits across many
files, often with no other backup mechanism — losing that to a bad overwrite or a destructive
edit is expensive to redo and sometimes genuinely unrecoverable (raw evidence can scroll out of
a log backend's retention before it's re-pulled). If there's a reason git can't be used, say so
explicitly and pick an alternative (a timestamped copy directory, a different VCS) before
editing starts — never proceed with zero backup by default.

**Commit every material change to `report.md` or a `findings-*.md` file as its own commit,
immediately after writing it — not batched at the end of a session.** "Material" means anything
that would also earn a `changelog.md` row (see "Changelog discipline" below): a new actor/target
confirmed, a conclusion escalated/refuted/corrected, a coverage gap closed, a new file created.
A commit this granular is what makes the commit hash in the changelog row actually useful — it
pins the reader to the exact diff that made the change, not to "whatever the file looked like
sometime that day." Write the commit message the same way as a changelog row: the fact that
changed, not the mechanism ("Confirm `151.64.9.44` as a 12th attacker IP", not "Subagent 3
finishes IP sweep"). Routine, no-op sweep updates (coverage extended, nothing found) can be
batched into the next material commit rather than each getting their own.

## Timestamp convention

Default: every timestamp outside a quoted raw log line — narrative text, summary rows, master
timeline rows, section headings, changelog entries — is written in PST/PDT (whichever is
currently in effect), not UTC/Zulu. Every **quoted raw log line** keeps its original timestamp
exactly as logged (almost always UTC/`Z` for a Kubernetes/cloud audit source), unconverted.
Never silently convert a value inside a quote. State this rule explicitly at the start of
`report.md` so a reader doesn't have to infer it from the first few rows, and hold it for the
whole investigation — don't let some rows drift back to UTC because the writer was looking at
a raw log line at the time. If the investigation's own humans genuinely work in a different
timezone than Pacific, override the default explicitly and state that instead — but PST/PDT is
the starting assumption, not UTC, since UTC-first narrative is what produces the most common
version of this mistake: a quoted raw `Z` timestamp bleeding into the surrounding prose
unconverted, read as if it were already local time.

When computing a duration or gap between two events, convert both to the same timezone first
(PST/PDT, per the rule above) and show the arithmetic if it's not trivial — a wrong duration
computed across a timezone boundary is a recurring, easy mistake and undermines trust in every
other number nearby once caught.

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

**State the current fact, not the history of how it was reached.** Once a row or section is
updated, write what is now known as a plain, undecorated statement — not "CORRECTED,
2026-11-07", "Reframed...", "NEW FINDING", or similar process labels inline in the timeline row
or in a findings file's main body. That labeling is exactly what `changelog.md` is for (see
"Changelog discipline" below); duplicating it inline narrates the same correction twice, in two
different voices, in two different files, and the inline copy goes stale the next time the fact
changes again while the changelog row (append-only) does not. The one exception is a findings
file's own explicitly-named "Corrections" or "Superseded" subsection, written for a reader
auditing how the understanding changed over time — confine process narration to that one
subsection and keep every other section in the plain, current-fact voice.

This ban applies to every cell in the row, not only the outcome/conclusion column. A time
cell reading `**Nov 2, 14:08:06** — **CORRECTED, ~2h earlier**` puts the process label in the
one place a reader is least likely to think to look for it — the Time column exists to be
scanned, not read for prose, so a label hiding there survives audit passes the longest. Give
the cell only the current time; if the fact that this row's time *moved* is worth recording,
it's a `changelog.md` row ("`23.151.8.10`'s earliest confirmed activity against
`lcls-dataminer` moved ~2h earlier, to 14:08:06 PST"), not a parenthetical riding along in the
timeline's own Time column.

The same defect survives in miniature inside a cell's own wording, not just as a visible
label. "5 `pods/exec` calls, not 4", "now confirmed to be three IPs, not one", "actually ran
over an hour, not 3 minutes" all name the superseded number as part of the sentence — the
reader has to notice it's being told what the count *used to be* alongside what it *is*. State
only the current count: "5 `pods/exec` calls" (and, if the correction itself is load-bearing
enough to need recording anywhere, that belongs in `changelog.md`, not folded into the fact's
own clause). An exception earns its place only when the comparison itself is the finding — not
the fact being corrected, but something the delta reveals, e.g. "two of the five calls carry no
scripted command at all, unlike the other three" states a property of the current evidence, not
the history of an earlier miscount.

A **status transition** written into the outcome cell is the same pattern with a verdict word
in place of a number: "Status: REOPENED, not closed", "no longer unresolved", "upgraded from
low to high confidence" all narrate a change in the investigation's own belief state rather
than stating the belief itself. A reader of the row doesn't need to know the row used to say
something else — they need to know what's true now. Write the current status plainly ("Status:
open — same source IP independently confirmed running the concurrent root-password spray,
throwing the node itself into question") and, if the fact that the status *changed* is itself
worth recording for someone auditing the investigation's own history, put that in
`changelog.md` ("Reopened the `ppascual`/`sdfk8sc021` session: confirmed concurrent with the
root-password spray from the same node"), never in the row that states the current fact.

## Topic-scoped timelines inside a findings file

A findings file covering several chronologically-ordered sub-events (a theft, a reconnaissance
burst, a follow-on probe, all against the same target within the same incident day) benefits
from its own local "Timeline of events" table near the top — distinct from, and never a
replacement for, `report.md`'s master timeline. The master timeline orders the whole incident
across every target; a topic timeline orders only this file's own events, at finer grain than
the master timeline would ever carry (the master timeline gets one row per *topic*, pointing
here; this table is where the topic's internal sequence actually lives). Add one once a topic
exceeds roughly four or five sub-events — below that, a paragraph or the existing evidence
tables already carry the sequence fine.

**State the implication, not just the mechanism, in the row itself.** A timeline row that
reports what a request returned, without also stating what that means for the incident, makes
the reader do the inference work the row should have done. "Prometheus `kube_secret_info`
query, returns Secret names only" is a fact; "confirms Secret *names* only — no `data` field,
so the attacker did not yet hold any Secret's actual contents at this point" is the same fact
plus the reason it's in the timeline at all. When a technical detail has a load-bearing
negative implication for the incident narrative (what the attacker *didn't* have yet, what a
mechanism *couldn't* do), write that implication into the row explicitly — don't leave it to be
reconstructed later from a detail three files away.

**Cross-reference by what the row proves, not by a number that will move.** A topic timeline's
rows point into the same file's own sections for the raw evidence (see "Numbered-section
cross-references are fragile" below for why those pointers need extra care whenever the file's
own structure changes) and, going the other direction, `report.md`'s master timeline should
cite the topic timeline's row by its event description, not just "see `findings-X.md`" — a
reader following the pointer should land in the right ten-line neighborhood, not reread the
whole file.

## Numbered-section cross-references are fragile — prefer stable anchors

Once more than one document cites a findings file's numbered sections (`§3.2`, `§4`), inserting
or reordering a section anywhere but the very end requires renumbering every section after the
insertion point, every in-file cross-reference to those sections, and every external citation
into them (typically in `report.md`). A single mechanical pass (a blind find/replace or regex
sweep across old-number → new-number) is easy to get subtly wrong — a rule meant to shift `§7`
to `§8` can also match and double-shift an already-correct `§8.1` into `§9.1` if the replacements
aren't ordered longest-match-first and aren't protected against re-matching their own output, and
a rule targeting this file's own numbers can just as easily clobber an unrelated numbered
reference into a *different* document that happens to share the same digits. Each of those
failure modes produces a reference that looks plausible (a real-looking section number) but
points at the wrong place, or at nothing — exactly the kind of error that's invisible on a quick
read and only surfaces when a reader actually follows the pointer.

**Fix, in order of preference:**
1. **Cite by heading text, not number, for anything another document points at**: "see
   `findings-authentik.md`, 'private signing-key theft'" never goes stale when a section is
   inserted before it, because nothing renumbers prose. Reserve bare `§N` numbering for
   references that stay entirely inside one file and are cheap to re-check in full whenever
   that file changes.
2. **Append new sections at the end rather than inserting mid-document** when the content
   doesn't have to live at a specific point in the reading order — this avoids the renumbering
   cascade entirely, at the cost of the file's section order not perfectly matching its logical
   order.
3. **If insertion mid-document is unavoidable and numbers must be kept**, renumber as one
   deliberate pass with explicit old→new pairs checked against the *content* at each line (not
   a blind digit substitution), then verify every single reference afterward by grepping for
   every `§N`/`§N.M` pattern in the file and manually confirming each one resolves to the
   heading it claims to — not just that the headings themselves got renumbered correctly. Treat
   this verification as mandatory, not optional, the same way the cross-reference audit pass
   (see "Verification cadence" below) treats any other claim-vs-source check.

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
| Date/time | Change | Findings file | Commit |
|---|---|---|---|
```

`Change` is one factual sentence — the new or corrected fact, stated directly, not the
activity that produced it. `Findings file` is the citation for where the full evidence lives,
exactly as everywhere else in this document. `Commit` is the short hash (`git rev-parse
--short HEAD` right after committing) of the commit that made this change — write the
changelog row and the commit in the same step: commit the material change first, then add the
changelog row citing that hash, so the row never points at a commit that doesn't exist yet or
goes stale waiting to be filled in. This is what makes "what changed and when" (the
changelog's own job, stated above) independently re-checkable: `git show <hash> -- report.md
findings-X.md` reproduces the exact diff the row describes, which a date/time stamp alone
cannot — two edits on the same file the same day are otherwise indistinguishable. Keep rows
short; this is a log, not a second report.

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
   Before clearing a privileged-looking identity as "just someone's normal access," confirm
   which authentication mechanism actually produces that identity string — a platform with
   more than one login path (cert-based vs. token/OIDC-based, say) writes a different value
   into the identity field per mechanism, so a human's routine credential-setup command for
   *one* mechanism does not explain an identity string that only *another* mechanism produces.
4. **Sweep backward and forward from every confirmed touchpoint.** Backward: how far before
   the "start" does this actor's signature appear — most incidents are discovered well after
   first contact. Forward: is activity still occurring, right now, at the moment of writing.
   Both directions need an explicit coverage statement (date range checked, date range not).
   See "Temporal inference" below — a confirmed touchpoint implies a standing assumption in
   each direction, not just a search for more touchpoints.
5. **Chase root cause as its own thread, not a byproduct.** "How did the initial credential/
   access get obtained" is usually the hardest and most valuable open question, and it is
   very easy to let an investigation wander off into cataloguing visible attacker activity
   without ever circling back to it. Keep it as a standing, explicitly-named open item until
   solved or until every plausible mechanism has been checked and ruled out with evidence.
6. **Validate before closing.** Before calling a thread done, re-run the step in
   "Verification cadence" below.

## Temporal inference — a confirmed event implies standing state, not just a point in time

A confirmed touchpoint is evidence of two things, not one: that the event happened, and that
whatever it required must already have been true, and whatever it grants must remain true
going forward, until something specifically closes it. Treat both as default working
assumptions the moment the event is confirmed — not conclusions to wait for more evidence
before drawing, and not things that need their own separate confirmation before being acted on
in the investigation's own reasoning.

**Forward**: a confirmed access grant is assumed to persist until an event specifically closes
it — a credential rotation, a session termination, a host rebuild, an explicit revocation.
"We saw them SSH in at time T" does not mean "they had access at time T" — it means "assume
they had access from T until something closes it," and the investigation's blast-radius
deliverable should treat every system reachable from that access as touched for the entire
open interval, not just at the instant of the observed login. This is why `findings-cert-storage.md`'s
`sdflogin003` host-integrity gap (an attacker had root; nothing in the logs shows it being
undone) is correctly treated as an open risk for the whole gap, not cleared the moment the
attacker's own session happened to end — the session ending is not the same event as the
access being closed, and conflating the two is the mistake this section exists to prevent.

**Backward**: a confirmed use of a credential, key, or access path implies that whatever
obtaining it required was already true strictly before the first confirmed use — the first
sighting of a successful SSH login with a given key is evidence that the key was already
obtained before that moment, not evidence that the key was obtained at that moment. Treat the
"how was this obtained" question as having a deadline earlier than the first confirmed use, and
scope the backward sweep (see "Investigation phases" above) to include that earlier window
specifically, not just "further back in case the same signature recurs." A first-sighting
timestamp is a ceiling on the theft/acquisition date, never a floor.

**State both inferred intervals explicitly, every time, distinguished from the directly
observed instants.** A table or timeline row that reports only the instant(s) actually seen in
a log — "credential used at T1, T2, T3" — understates the finding. State the inferred interval
alongside it: "credential confirmed in use T1–T3; assumed held from before T1 (undetermined
start) through at least T3, and not confirmed revoked/rotated until <event, time>, if ever."
This is a different claim from the observed instants and needs its own citation if the closing
event is itself confirmed — don't let "last seen at T3" silently read as "access ended at T3."

**This generalizes past credentials to every resource class the investigation tracks** —
network reachability (if a pod could reach a host once, assume it still can unless a
NetworkPolicy or firewall change is confirmed), RBAC grants (if a binding was effective once,
assume it still is unless the binding or its subject was confirmed changed), data exposure (if
a secret's value was read once, assume the reader retained a copy indefinitely — rotation
closes future use of that value, it does not retroactively un-expose the copy already taken).
Apply the same pattern each time: name what the confirmed event implies was already true
before it, name what it implies remains true after it, and name the specific event (if any)
that would close each direction — don't leave either direction as a silent default of "we only
know what we saw."

**Do not let this license weaker evidence standards.** The inferred interval is still a
hypothesis in the sense of "Fact vs. hypothesis" above — label it as such ("Assumed held from
before T1; not independently confirmed") rather than writing it into the record with the same
confidence as a directly observed instant. What changes is the default: absent a specific
closing event, the open interval is the working assumption the rest of the investigation reasons
from (e.g. in scoping what to check as touched/reachable), not something that has to be proven
open before being treated as open. A later pass that finds the closing event (rotation
confirmed, access revoked, host rebuilt) narrows the interval and that narrowing itself follows
the normal correction discipline above — update the row, note the fact plainly, log the change
in `changelog.md`.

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

**Adaptive window sizing — don't guess the window, converge on it.** On an unfamiliar or
flaky backend, don't pick one time-window size and retry it on failure (that just repeats the
same timeout). Instead, treat the window size itself as the thing being searched for, using a
cheap probe-and-adapt loop:

1. Start with a deliberately small window — one you're confident will return well inside
   the backend's own timeout (a rough target: fast enough that you're not waiting near the
   edge of what previously failed, e.g. aiming for a response in a few seconds, not the 20-30s
   a prior query choked at).
2. On success, grow the window for the next query (doubling is a reasonable default) and
   continue sweeping forward with the larger size — most of the time range doesn't need the
   smallest possible chunk, only the parts that are actually expensive.
3. On failure (timeout, oversized-result error, or a busy/rate-limit response), shrink the
   window sharply (halving, or back to the last known-good size) and retry that same
   sub-range — never skip the time range a failed query covered, and never widen to "push
   through" a failure (this restates, with a mechanism, the rule in "Retry discipline" above).
4. Remember the last successful window size across the whole sweep as a standing estimate —
   don't re-probe from the smallest size at the start of every new sub-range once the backend's
   rough capacity is known for this query shape; start the next chunk near the last size that
   worked and adapt from there.
5. Cap growth at a ceiling you choose once you have evidence of where cost starts climbing
   sharply (watch for queries that succeed but take noticeably longer as the window grows —
   that's the signal to stop doubling, not wait for an outright failure).

This converges on an efficient chunk size empirically, per query shape and per backend, rather
than hand-picking one window size for an entire sweep and eating a timeout every time that
guess is wrong. The right size differs by query shape (a broad substring filter saturates at a
smaller window than a narrow structured-field filter) and by how busy the backend currently is
(see the concurrency note below) — re-adapting within a single sweep, rather than fixing a
constant up front, handles both.

**Query-shape safety against a log backend.** A bare substring filter on a common word (for
example matching the literal text "exec" rather than a structured field) can pull in oversized,
unrelated payload content hiding in the same log line and crash the query connection outright
("message too large to parse") — a worse failure than a clean timeout, because it gives no
signal about whether to retry or narrow. Prefer filtering on the literal, quoted key:value
substring the log format actually uses for structured fields (e.g. matching `"subresource":
"exec"` rather than bare `exec`) — this is both more precise and far cheaper, because it can't
accidentally match unrelated free-text payload content elsewhere in the line. When a new query
shape is untested against a given backend, validate it on a short, known-active window before
trusting it over a wide range; a shape that returns cleanly at one hour but times out or crashes
at ten minutes is telling you something about cost, not about data volume.

**Don't trust a separate readiness/health-check endpoint over a real query.** A backend's own
"are you up" probe can report stale or outright wrong status in either direction — reporting
down while real queries succeed, or reporting ready while a real query still times out. Before
concluding genuine downtime (or genuine health) from a readiness probe alone, run one real
minimal query and let its actual outcome override the probe's claim.

**A separate agent's own queries against the same backend count against the concurrency
bound just as much as another subagent's would — including the orchestrator's own direct
queries.** If you launch a background sweep and then continue issuing your own queries against
the same log backend while it runs, you are two concurrent consumers, not one plus an idle
observer; expect rate-limiting/contention and don't mistake it for a backend outage. Either
hold off on direct querying until the background sweep reports back, or explicitly account for
it in the concurrency ceiling.

## Bulk-exporting a wide time range off a flaky backend

Some investigations need a full range of raw logs pulled to local disk — to free the
investigation from a backend that's rate-limited, degraded, or has a retention window shorter
than the investigation needs, or simply so every subagent isn't competing for the same live
query capacity. This is a distinct task from an investigative sweep (it isn't trying to answer a
question, just land the data), but it hits the same backend reliability problems, so it needs
its own standing design, not an ad hoc script improvised mid-investigation.

**Treat it as one background, long-lived, resumable driver process**, not a sequence of
foreground calls:

- **Unit of work = one small, fixed time slice** (an hour is usually the right size — small
  enough that a crash or a bad slice loses little, large enough to keep per-slice overhead
  low). Fetch, write to its own file, and mark done, one slice at a time, never batching
  multiple slices into one in-memory structure that could be lost together.
- **A durable, human-readable manifest, rewritten after every completed slice** — one row per
  slice, with status (`complete` / `incomplete` / `not attempted`), size, and line count. This
  is the resume mechanism: on restart, reread the manifest, skip everything already `complete`,
  and redo anything `incomplete` or `not attempted` from scratch. An `incomplete` status must be
  distinct from `complete` — a slice where some sub-range failed after every retry is not the
  same as a clean fetch, and silently treating it as done loses data permanently (this is the
  same "unchecked rounds to clean" failure named in `references/pitfalls.md`, applied to a
  literal export rather than a sweep's conclusion).
- **A file already on disk is not proof the slice is done** — trust the manifest's own
  `complete` marking, not the mere presence of a same-named file. A process killed mid-write can
  leave a truncated file that looks superficially plausible; re-verify (or simply redo) any
  slice the manifest doesn't explicitly mark complete, even if a file for it already exists.
- **A clean, out-of-band stop signal** (a sentinel file the driver checks before starting its
  *next* slice, not a signal handler expected to interrupt mid-fetch) — this lets the operator
  halt the driver between slices without corrupting whatever slice is in flight, and without
  needing to kill the process. Document where the check happens (between slices, not inside
  one) so an operator waiting for it to stop knows roughly how long that takes: up to one
  slice's full fetch-and-retry time, not immediate.
- **Separate retry classes for different failure shapes, as in the adaptive-window and
  retry-discipline sections above**: a transient network/session error gets retried in place
  (no bisection — a smaller window doesn't fix a dropped connection, it just creates more
  sub-ranges exposed to the next blip); a size/timeout-shaped error gets the window bisected.
  Conflating the two either wastes retries on a problem narrowing can't fix, or bisects a
  problem that narrowing didn't actually cause.
- **The driver's own session/auth state needs periodic, proactive refresh** for a job expected
  to run for hours or days unattended — re-establish the backend session on a fixed age
  threshold rather than waiting for it to fail, and re-read any credential from its on-disk
  source on every use rather than caching it in memory, since an external process may rotate it
  while the driver is running.

**Direction of traversal is a design choice, not an incidental default — set it to match what
the investigation actually needs first.** The naive choice (start of range, moving forward) is
often not the most useful one: if the investigation's priority is the incident window and its
immediate aftermath, start there and walk backward toward the range's earlier boundary (or
export the incident window as its own small job first, then backfill the wider historical range
separately). Changing direction after a driver has already made partial progress is safe
exactly because of the manifest/resume design above — stop the driver cleanly (via the sentinel
file, not a kill), change the slice ordering, and restart; already-complete slices are
untouched and skipped either way, so no completed work is lost or redone by reversing direction
partway through.

**This export is infrastructure for the investigation, not a substitute for it.** Running it
in the background does not reduce the live-query concurrency bound (above) to zero — it is
itself one consumer against the same backend while it runs, and should be counted as such
rather than treated as a free parallel task just because nothing is watching it synchronously.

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

## Fact vs. hypothesis — verify before writing, and never blur the two

A findings file is a record of what was checked and what the evidence showed — not a place to
reason out loud. Everything written into a findings file or `report.md` as fact must have been
independently verified against raw evidence by whoever is writing it down, not inherited from a
prior summary, a subagent's unverified claim, or what seems plausible. "Verified" means: the
exact query or command was actually run (or re-run) and its actual output was read, not
assumed, not remembered from an earlier pass, and not accepted because a prior document already
said so. See `references/pitfalls.md`, "Unverified subagent claim becomes cited fact" — that
pitfall is this rule's single most common violation, and the fix described there (re-run the
check yourself, or explicitly label the claim unverified) is not optional before a claim enters
a findings file.

**A findings file states what the evidence shows, not what it suggests, implies, or might
mean.** Draw a hard line between two kinds of sentence:

- A **fact**: directly supported by a specific, cited, re-checkable piece of evidence — a log
  line, a query result, a file's contents, a command's output. Write these in the main body of
  the findings file, next to the evidence that proves them.
- A **hypothesis**: a possible explanation, interpretation, or next step that the evidence does
  not yet establish. These belong in their own clearly-labeled section or sentence — never
  interleaved with facts so a reader has to guess which is which.

Never let a hypothesis migrate into the main body dressed as a fact. Concretely:

- Label every hypothesis as a hypothesis, explicitly, at the point it's written — "Hypothesis,
  not yet checked:", "Working theory:", "Unconfirmed — consistent with but does not prove:".
  A sentence that states a possible mechanism, motive, or connection without one of these
  markers reads as established fact to the next person who skims it, and the label is what
  prevents that misread.
- Never write "likely", "probably", "appears to", "seems consistent with", or similar hedges as
  a substitute for a label. A hedge still reads as the author's confident best guess; a label
  states plainly that the claim is unverified and names what would verify it. "This probably
  explains the password leak" is a fact-shaped sentence wearing a hedge; "Hypothesis, not
  checked: X could explain the password leak. Would be confirmed by finding Y." is a correctly
  labeled one.
- A correlation (same time, same actor, same session) is a fact about correlation; a causal or
  explanatory claim built on it is a hypothesis until a mechanism is separately confirmed — see
  `references/pitfalls.md`, "Overstated causal link from mere correlation." State the
  correlation as the fact it is, then label any causal reading of it as a hypothesis, not as
  the same sentence with more confidence.
- When a prior finding already labeled something a hypothesis and a later pass neither confirms
  nor refutes it, the label stays — don't let repetition across documents quietly upgrade a
  hypothesis to a fact just because it's been written down several times.

**Mark the exception, not the default.** Every fact in a findings file or `report.md` is
already required (above) to be independently verified against raw evidence before it's
written down — that is the baseline, not an achievement, so don't decorate a verified claim
with "independently re-verified this session," "confirmed via direct re-query," or similar.
A findings file whose claims are tagged "verified" throughout reads as if verification were
optional and this one instance earned a badge for doing it anyway; it also inflates the file
with a phrase repeated on every line that carries no information once the file's own
up-front rule already guarantees it. Only mark the opposite case, because that's the one the
next reader cannot otherwise detect: a claim that has **not** itself been independently
checked against raw evidence by whoever is writing it down — inherited from a prior pass,
taken from a subagent's summary, or restated from an earlier document without re-running the
query. Label that plainly and specifically: "Not independently re-checked this session;
relies on the raw lines already quoted in `findings-X.md`" or "Carried forward from the
2026-10-30 pass, not re-verified here." A gap in verification is itself a fact worth a
sentence; a verified fact needs no sentence announcing that it is one. When re-stating an
earlier finding (in a summary, a timeline row, a cross-reference), carry an *unverified*
status forward explicitly — don't let a restatement read as freshly confirmed just because
it's phrased in the confident voice that `references/technical-prose.md`-style writing
otherwise calls for.

**Cross-reference before writing, not after.** Before a new finding goes into a findings file,
check it against every existing row in the identity-correlation table and every relevant prior
finding on the same actor/asset/timeframe (see "Cross-correlating access signals" above and
"Verification cadence" below) — a new claim that contradicts, duplicates, or extends an
existing one should say so explicitly in the same edit, not be written in isolation for a later
audit pass to notice. Writing first and cross-referencing later is how the "stale correction"
and "two parallel status lists" pitfalls (`references/pitfalls.md`) get into a document in the
first place.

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
numbers that don't trace to any actual query result; a deliberate filter exclusion (made to
keep a sweep's signal clean) that silently becomes a permanent blind spot nobody circles
back to check on its own merits; a suspicious-looking field value (an unstamped version
string, an unsubstituted placeholder) mistaken for tampering without checking what the real
tool actually emits under normal build conditions.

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
