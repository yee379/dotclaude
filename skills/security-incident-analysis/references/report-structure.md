# Report structure templates

Generic templates. Adapt column names/fields to what the actual investigation tracks, but
keep the shape: every row traceable to a source, every coverage claim explicit about its
boundaries.

## Changelog row (in `changelog.md`, separate file from `report.md`)

Append-only, newest row at the bottom, never edited or reordered after being written — a
correction to an old row is a new row, not an edit to the old one.

```
| Date/time | Change | Findings file |
|---|---|---|
```

- **Date/time**: when the update to the record was made (investigation time), not when the
  incident event occurred (that's the master timeline's job).
- **Change**: one factual sentence stating what is now known, in plain declarative prose —
  never provenance ("subagent X found...", "a sweep turned up..."). State the fact, not who
  produced it or how. Examples of the right register: "Confirmed `151.64.9.44` as a 12th
  attacker IP, Oct 27 WAR-file exfiltration against `srs-groupmanager`." "Refuted the ESO
  controller as the secrets-leak mechanism — RBAC grant real, never exercised." "Corrected
  the Authentik DB-dump window from 3 minutes/1 IP to over an hour/3 IPs."
- **Findings file**: the citation backing the change, same discipline as every other table
  in this document.

Only material changes get a row: a new actor or target confirmed, a conclusion escalated/
refuted/corrected, a coverage gap closed, a scope change to the blast radius. A routine
sub-window sweep that came back clean and changed nothing is not a changelog entry — it
belongs in the relevant findings file's coverage section, not here.

## Master timeline row (in `report.md`)

One row per confirmed event, in chronological order. A markdown table with columns similar
to:

```
| Time | Actor | Action | Target | System/Scope | Outcome | Evidence |
|---|---|---|---|---|---|---|
```

- **Time**: use one consistent timezone/format for the narrative column, and preserve the
  log's own original timestamp format verbatim wherever a raw value is quoted elsewhere —
  never silently convert a quoted raw value.
- **Actor**: the identity/source as best attributed at time of writing. If attribution is
  uncertain, say so in-line ("unconfirmed," "same session as row N, different capability")
  rather than presenting a guess as settled.
- **Evidence**: always a citation to the specific findings file (and ideally section) that
  contains the raw proof — never a bare assertion with no pointer.
- **Action/Outcome cells**: keep to a phrase stating what happened and why it matters, not a
  narrative — the findings file is where the raw log line lives, the timeline row is where
  the reader scans a hundred of these in sequence.
- When a row's conclusion is later corrected, don't delete the old row silently — either
  update it in place with an explicit "(corrected, see below)" note, or add a new row and
  mark the old one superseded. A reader scanning the timeline should never be looking at a
  stale conclusion without a visible flag that it changed.

## Findings file template (`findings-<topic>.md`)

```markdown
# Findings: <specific, descriptive topic — not a date or session label>

**Task:** <the specific question this file answers>

## Result: <one-line verdict — found / not found / partially resolved>

<One or two sentences: WHY this matters for root cause / attribution / blast radius.
Not how it happened — the evidence below shows how. State the conclusion, not the trail
to it.>

<Raw evidence: exact log lines, exact queries used, exact timestamps/identifiers,
quoted verbatim in a code block. If there are two or more events/hosts/identities
sharing the same facts, that's a table (time, actor, action, outcome), not a paragraph
describing each one in turn. If the mechanism has multiple hops (a request crossing
systems, a pivot chain), draw it as a diagram with each hop labeled, not as a sentence
walking through the hops in sequence. Never paraphrase a timestamp, IP, status code, or
field value into prose — quote it.>

## Coverage

<Explicitly state what time range / hosts / filters were actually checked, and —
just as importantly — what was NOT checked and why (budget, outage, out of scope).
A reader must be able to tell "clean" apart from "not yet attempted" at a glance. A
table (sub-window × status × reason) scales better here than a bulleted list once
there are more than a handful of sub-windows.>

## Conclusion

<What this does and does not establish, in one or two sentences — the "why," stated
directly. Flag explicitly if this conclusion is provisional pending something else
being resolved.>

## Still open

<Anything this file raises but doesn't answer — the seed for the next investigative thread.>
```

Keep one file per coherent topic, extend it in place as new evidence arrives rather than
creating a near-duplicate file for every follow-up pass on the same question — but if a
follow-up substantively corrects an earlier section, mark the correction explicitly in place
(don't silently delete the old text) so the history of what was believed and why is visible.

## Actors-and-targets roster

A short, flat table at the very top of `report.md`, above the master timeline — the first
thing a reader sees, answering "who and what is this investigation even about" in under a
minute, before they read a single timeline row. Distinct from the cross-reference and
identity-correlation tables below: those map *touches* (who touched what, which axis
matches); this one is just a roster — every actor and every target worth naming, each in one
row, no relationships yet.

Split into two short tables, actors and targets, rather than one mixed table — the columns
genuinely differ and conflating them makes both harder to scan:

```
### Actors
| Identity | Type | Role in this incident | Status | Evidence |
|---|---|---|---|---|
```

`Type` covers whatever the investigation actually has: an external IP, a stolen service
credential, a human account, a vendor/third party. `Status` is a short tag — confirmed
hostile, confirmed legitimate, unresolved/ambiguous — kept current as attribution firms up.
`Evidence` is never free text here — it is the same citation(s) (findings file, and the
master-timeline row/section if one exists) that back the row's claim, so the roster is a
jumping-off point into the full record, not a second, uncited copy of it.

```
### Targets
| System/asset | Type | Why it matters | Status | Evidence |
|---|---|---|---|---|
```

`Type` covers server, service, pod/container, data store, credential store, person (a human
whose account or access was the target, as opposed to the actor list above). `Why it matters`
is one phrase — the *why*, not the *how* (per "Write evidence, not prose about evidence") —
e.g. "holds the credential later used for lateral movement," not a re-narration of the attack
path. `Status` is a short tag: compromised, touched/not compromised, cleared, remediated.
`Evidence` follows the same rule as the actors table: a real citation, not prose.

**Do not let this roster duplicate a more detailed table elsewhere in `report.md`.** If the
investigation already tracks a more granular per-asset table (pod→node placement, IP→asset
cross-reference), the roster's job is to be the one-row-per-actor/target *summary* of that
table, pointing to it via the `Evidence` column — not a second table restating the same rows
at the same granularity. When a more detailed table already exists, merge: keep the detailed
table as the source of truth, and make the roster's `Evidence` column cite it directly rather
than letting both tables drift independently as the investigation updates. If the roster and
a detailed table start disagreeing with each other, that is the same "stale correction" bug
as anywhere else in this document (see `pitfalls.md`) — fix it the moment it's noticed, don't
leave two versions of the same fact standing.

Keep both tables short — a handful to a few dozen rows, not every single IP or pod that ever
appeared in a log. The bar for inclusion: would a reader new to this investigation need to
know about this actor/target to understand the shape of the incident? If yes, it's here; if
it's a supporting detail, it belongs in a findings file instead. Update both tables as
attribution and scope firm up — an actor moving from "unresolved" to "confirmed hostile" or a
target moving from "touched" to "compromised" should update the row in place, the same
discipline as everywhere else in this document.

## Attacker-identity / asset cross-reference table

A standing table (in `report.md`, typically near the top as a reference section) mapping
every confirmed actor identity/source to every system/asset/credential they touched —
this is the fastest way to answer "what is the blast radius" and "did this one actor touch
that other system" without re-reading the whole timeline.

```
| Asset (system/credential/data store) | Scope (namespace/account/owner) | Location (host/node/region) | Confirmed actor identities | Evidence |
|---|---|---|---|---|
```

Keep this table current as new assets or identities are confirmed — it should always
reflect the live state of the investigation, not a snapshot from early on. When in doubt
about whether something belongs here, the test is: "would this matter to someone scoping
remediation/rotation work?" — if yes, it belongs in this table, not just buried in a
findings file.

## Identity-correlation table

A standing table, one row per confirmed touchpoint, one column per independent identity axis
— this is what makes a cross-axis match (same key fingerprint, different source IP; same IP,
different cert) visible at a glance instead of requiring a re-read of every findings file.

```
| Time | Source IP | SSH key / cert fingerprint | Session/token ID | Host/system | User-agent / tooling | Findings file |
|---|---|---|---|---|---|---|
```

Fill in only the axes that actually apply to a given touchpoint (an API call may have no SSH
fingerprint; an SSH login may have no token ID) — a blank cell is informative, not an error.
Before adding a new row, scan every existing row's columns for a match against the new
touchpoint's values; a match on any single column is the seed of a cross-correlation finding
and should be called out explicitly in prose (the *why* — what the match means for
attribution), not just left sitting in the table for the reader to notice.

## Status / outstanding-items table

**One table, not two parallel lists.** An "outstanding items" list and a separate "next-steps
status" list inevitably end up tracking the same items from two angles, and the moment one
gets updated without the other, they contradict each other — one says "not completed," the
other says "done," for the identical item. This is the single most common instance of the
"stale correction" bug in `pitfalls.md`, and it is structural: two lists covering overlapping
ground will drift apart regardless of how careful any single edit is. Merge on sight,
whenever a second such list is noticed, rather than letting both persist and trying to keep
them in sync.

```
| Item | Status | Detail | Evidence |
|---|---|---|---|
```

- **Item**: the question or task, named once, the same name every time it's referenced
  elsewhere in the document.
- **Status**: a short tag — done, refuted, escalated, partially completed, in progress,
  not completed, still open — kept current. This is the only column that should ever need
  updating as work progresses; `Item` and the row's identity stay fixed.
- **Detail**: one or two sentences, the *why*/*what it means*, not a re-narration of the
  investigation — per "Write evidence, not prose about evidence" above.
- **Evidence**: the citation, same discipline as everywhere else in this document.

When an item's status changes, update the row in place. Never leave an old "not completed"
row sitting in one place while a newer table elsewhere says the same work is done — if both
exist, that is the bug, not two acceptable framings of the same fact.
