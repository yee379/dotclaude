# Report structure templates

Generic templates. Adapt column names/fields to what the actual investigation tracks, but
keep the shape: every row traceable to a source, every coverage claim explicit about its
boundaries.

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
- When a row's conclusion is later corrected, don't delete the old row silently — either
  update it in place with an explicit "(corrected, see below)" note, or add a new row and
  mark the old one superseded. A reader scanning the timeline should never be looking at a
  stale conclusion without a visible flag that it changed.

## Findings file template (`findings-<topic>.md`)

```markdown
# Findings: <specific, descriptive topic — not a date or session label>

**Task:** <the specific question this file answers>

## Result: <one-line verdict — found / not found / partially resolved>

<Raw evidence: exact log lines, exact queries used, exact timestamps/identifiers.
Quote verbatim — do not paraphrase a log line away.>

## Coverage

<Explicitly state what time range / hosts / filters were actually checked, and —
just as importantly — what was NOT checked and why (budget, outage, out of scope).
A reader must be able to tell "clean" apart from "not yet attempted" at a glance.>

## Conclusion

<What this does and does not establish. Flag explicitly if this conclusion is
provisional pending something else being resolved.>

## Still open

<Anything this file raises but doesn't answer — the seed for the next investigative thread.>
```

Keep one file per coherent topic, extend it in place as new evidence arrives rather than
creating a near-duplicate file for every follow-up pass on the same question — but if a
follow-up substantively corrects an earlier section, mark the correction explicitly in place
(don't silently delete the old text) so the history of what was believed and why is visible.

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

## Status / outstanding-items section

Keep one list of items still open and one of items resolved (or merge into one list with an
explicit status per item: done / refuted / escalated / still-open). When an item's status
changes, update it in place rather than leaving an old "not completed" note sitting next to
a newer section that says the same thing is done — this exact contradiction is one of the
most common and most confusing bugs this kind of document accumulates over a long
investigation (see `pitfalls.md`, "stale correction").
