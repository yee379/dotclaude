# Common pitfalls, generalized

Every one of these is a documented, real failure mode from past investigations, abstracted
away from the specific case. If you catch yourself doing any of these, stop and fix it before
writing the conclusion down.

## Wrong-pivot-point search

Searching for an actor's real-world identifier (their actual source IP, their actual
username) at a layer of the system where that identifier has already been translated away —
by NAT, by a reverse proxy, by a service re-authenticating on the caller's behalf — and then
concluding "no evidence found, therefore this didn't happen / isn't reachable."

**Why it happens**: the investigator correctly identifies *what* to search for but doesn't
first establish *which layer* of logging would actually contain it. The search runs
successfully (zero results, no errors), which feels like a conclusive negative, but it was
never capable of finding the thing being searched for.

**Fix**: before concluding a negative, explicitly trace the request path and identify which
field, at which layer, would actually carry the signal — then search for that. If you can't
trace the path confidently, say so and flag the negative result as low-confidence rather than
conclusive.

## Guaranteed-empty filter bug

A text filter that, due to a punctuation/quoting mistake (an extra or missing quote mark,
character, or delimiter right at a variable boundary), can structurally never match any real
log line — so every query against it returns zero results, which gets reported as "swept,
clean" when it was actually "swept nothing."

**Why it happens**: the filter looks plausible on inspection and the query executes without
error — a silent logical bug, not a runtime failure, so nothing flags it.

**Fix**: whenever a sweep returns suspiciously uniform zero-results across every window
(especially many different time ranges all returning exactly zero), sanity-check the filter
against at least one known-positive case or a broader version of the same filter before
trusting the negative. If the broader filter returns real hits and the specific filter
doesn't, the specific filter is probably broken, not the data.

## Rounding "unchecked" up to "clean"

Treating a window that was never actually queried (because of time pressure, an outage, or
simply never getting to it) the same as a window that was queried and came back negative.
Compounding version: a later pass inherits the "clean" label from an earlier summary without
re-checking, and the fact that it was never actually swept quietly disappears.

**Why it happens**: "not yet checked" and "checked, clean" look identical in a casual
summary if the summary doesn't carry the distinction forward explicitly.

**Fix**: every coverage statement needs three possible states per sub-window, not two: swept
and clean, swept and found something, or not yet swept — and the third state must say so
explicitly every time it's referenced, not just the first time.

## Unverified subagent claim becomes cited fact

A subagent reports a conclusion (possibly reasonable, possibly summarizing a prior pass
rather than re-running the check itself) and that conclusion gets written directly into the
permanent record as an established fact, without anyone independently re-running the
underlying query against raw evidence.

**Why it happens**: subagent output looks the same whether it's freshly verified or
inherited/assumed, and under time pressure it's faster to trust it than to re-check.

**Fix**: before writing any subagent's conclusion into a findings file as fact, confirm it
cites specific, re-checkable raw evidence (an exact query, an exact log line, an exact
timestamp) rather than a paraphrase of a prior summary. If it doesn't, either re-run the
check yourself or explicitly label the claim as unverified until something does.

## Stale correction — the fix didn't propagate

A finding gets corrected, reversed, or escalated in its own findings file, but every other
place that cited the old version of the conclusion (a master-timeline row, a summary
paragraph in the central report, a status/outstanding-items list, a different findings file
that referenced it) keeps the old wording. The document now contradicts itself, and whichever
section a reader hits first determines what they believe.

**Why it happens**: a correction is a single edit in a single place; the places that need to
inherit the correction are scattered and easy to forget, especially mid-investigation when
many threads are live at once.

**Fix**: whenever a finding's conclusion changes, grep the entire document set for every
other mention of it before considering the correction done. Treat "did I update every
reference" as part of the definition of done for a correction, not an optional follow-up.
This is exactly what the periodic cross-reference audit pass (see main skill file) exists to
catch — run it regularly, not just once at the end.

## Two parallel status lists, drifted apart

A structural special case of the stale-correction bug above, common enough to name on its
own: an "outstanding items" section and a separate "next-steps status" or "recommendations"
section both track the same work, from two different angles, written at different points in
the investigation. One gets updated when an item resolves; the other doesn't. The document
now directly contradicts itself — one section says an item is "not completed," another says
the identical item is "done" — and because the two sections use different words for the same
item, a cross-reference grep for the exact phrase that changed may not even catch it.

**Why it happens**: the two lists feel like they're tracking different things (what's left to
do vs. whether a specific recommendation was followed) when they're actually the same
underlying set of facts viewed twice. Each list gets maintained independently because neither
author realizes it's the same list.

**Fix**: the moment two status-tracking lists are noticed covering overlapping ground, merge
them into one table — don't try to keep both in sync, that's the failure mode, not a
mitigation for it. See `report-structure.md`, "Status / outstanding-items table."

## Fabricated-looking precise numbers

A specific-sounding number (a session count, an exact end timestamp, a byte count) appears
in a summary or timeline row that doesn't trace back to any actual query result in any
findings file — often because it was extrapolated, misremembered from a different event, or
simply invented to sound precise while writing quickly.

**Why it happens**: precise numbers read as more credible than vague ones, which creates a
subtle incentive to manufacture precision even when the underlying evidence doesn't support
it — especially when drafting a summary row from memory rather than copying directly from
the source finding.

**Fix**: every specific number in the central report should be traceable, in seconds, to a
specific line in a specific findings file. If you can't find the source for a number you're
about to write, that's the signal to go verify it rather than keep it on the strength of how
plausible it sounds. The periodic cross-reference audit should specifically check numbers
against their sources, not just conclusions.

## Overstated causal link from mere correlation

Two pieces of attacker activity (two tools, two sessions, two IPs) occurring close together
in time or from the same actor get described as one causing the other ("A led to B"), when
the actual evidence only supports "A and B happened near each other, same actor."

**Why it happens**: a causal narrative is more satisfying and easier to summarize than "two
unexplained things happened around the same time," so the stronger claim creeps in during
write-up even when the investigation itself only established the weaker one.

**Fix**: explicitly check for a mechanism (does a plausible path actually exist from A to
B — file/network/credential reachability) before writing a causal claim. If only timing
correlation exists, say exactly that: "same operator session, two capabilities, no confirmed
pipeline between them" — not "A led to B."

## A deliberate filter exclusion becomes a permanent blind spot

A sweep's filter correctly excludes a known-noisy identity (a shared bootstrap/root
credential, a routine service account) to keep the signal visible — the exclusion is the
right call for that sweep's purpose. But once it ships, the excluded identity is never
swept on its own merits by anything else, because every later sweep either copies the same
exclusion or nobody thinks to ask "what did we filter *out*, and has anyone looked at that
on its own terms?" The excluded identity can sit unexamined for the rest of the
investigation, even though it structurally could have been the thing being searched for.

**Why it happens**: an exclusion that was clearly correct when written doesn't look like a
gap — it looks like good filtering. There's no natural prompt to go back and check what the
filter was hiding, especially once the sweep that used it is marked "done."

**Fix**: every time a sweep's filter excludes an identity to reduce noise, record that
exclusion explicitly as its own open item — "excluded `X` from this sweep; `X`'s own
activity has not been separately reviewed" — not just a filter detail buried in a query
string. Revisit excluded identities with a dedicated, differently-scoped sweep once the
main thread settles, especially if that identity is privileged enough that its activity
*could* be the mechanism under investigation. A later, unrelated query that happens to use a
broader filter and stumbles onto the excluded identity is luck, not coverage — don't let
finding something that way substitute for deliberately checking.

## A suspicious-looking artifact mistaken for evidence of tampering

A field value looks wrong on sight — a version string of `0.0.0`, a placeholder like
`$Format` that was obviously never substituted, a user-agent that doesn't match what the
named tool "should" send — and gets treated as a sign of spoofing or hand-crafted attacker
tooling, without checking what the real, legitimate tool actually produces under normal
build conditions.

**Why it happens**: an oddity reads as suspicious because it doesn't match a mental model
of what a "properly built" artifact looks like — but that mental model is often wrong, or
incomplete, for tools that fall back to a placeholder when built without a release
pipeline's version-stamping step. The suspicion is a reasonable first reaction; treating it
as a conclusion without checking is the error.

**Fix**: before concluding a field value is spoofed or fabricated, find the actual source
or build configuration of the tool it claims to be from and check what that tool emits
under an unstamped/dev build. A placeholder that looks broken is frequently a well-known,
documented artifact of a specific build toolchain (e.g. a `git archive` `export-subst`
placeholder, a library's hardcoded fallback version string) — one lookup settles it either
way, and the lookup is cheap compared to the cost of chasing a false lead or, the opposite
failure, dismissing a real spoofing attempt because "it looked like the usual placeholder."

## A stale architectural premise blocks a real signal for the rest of the investigation

An early pass concludes that a given log source structurally cannot carry a certain signal
(e.g. "the host-level log never carries per-tenant/per-namespace detail, only the tenant's own
log does") and that premise gets treated as settled fact for the rest of the investigation.
Every later sweep for that signal is then scoped only to the sources the premise says can carry
it — and the host-level source, which the premise wrongly excluded, is never queried for it
again, even as new filters and query shapes are developed that would have found it.

**Why it happens**: the premise was reasonable when first stated (often based on an early,
narrower test that happened not to find the signal) and nothing about later work naturally
revisits it — a scoping decision made once doesn't look like a hypothesis still in need of
checking, it looks like settled architecture.

**Fix**: treat any claim of the shape "this log source cannot contain X" as itself a finding
that needs its own re-verification pass, not a permanent architectural fact — especially once
new query shapes become available that weren't tried when the claim was first made. The moment
a differently-filtered query against the "can't contain it" source actually returns the signal,
explicitly flag every place that premise was relied on to scope a prior sweep, since those
sweeps' negative conclusions are now suspect, not just incomplete.

## A subagent's negative conclusion survives inside its own flagged gap

A subagent explicitly names a time window or scope as not yet checked, then states a negative
overall conclusion anyway ("X was never observed") that is only true if that flagged gap is
also clean — without anyone going back to check the gap before the conclusion ships. The
caveat and the verdict sit right next to each other in the same document, and the contradiction
is easy to miss because the caveat reads as due diligence rather than as a live hole in the
verdict it's attached to.

**Why it happens**: naming the gap feels like the honest, complete version of the finding —
the author did disclose it — but disclosure is not the same as resolution, and a reader (or a
later pass) tends to absorb the confident verdict and skim past the caveat underneath it.

**Fix**: a flagged-but-unswept window attached to a negative conclusion means the conclusion is
provisional, not final — treat "not yet checked: window W" plus "X never occurred" as an
internally inconsistent pair that must be resolved (by actually checking W) before the
conclusion is written into `report.md` as settled. When closing exactly the window a prior
pass flagged, expect to find something — that's precisely the condition the flag was raised
for — and don't be surprised when the "clean" verdict around it turns out to need correcting.

## Subagent overspawn collapsing the investigation's own data source

A subagent, given a broad task, spawns further subagents to parallelize it; those spawn more;
the aggregate concurrent load against the log/audit backend exceeds what it can handle, and
the backend starts failing for everyone. Every agent independently reports "the backend is
down" without realizing the fleet itself is the cause — the fix (reducing concurrency) looks,
from inside any single agent, like someone else's problem.

**Why it happens**: delegation is cheap to request and the cost of over-delegating is not
visible to the delegating agent — it only shows up as a shared-resource failure days later.

**Fix**: treat this as a standing rule, not a one-time catch: explicitly instruct every
subagent not to spawn further subagents, and keep a running awareness of how many agents are
concurrently active against the same backend. If a backend outage is reported, check active
agent count before concluding it's a genuine external outage.
