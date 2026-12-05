---
name: standards-review
description: Standards-conformance review of a plan. Identifies the external standards a change implements or departs from — RFCs, W3C/ISO/IEEE specs, NIST, OWASP, CIS, Kubernetes conventions, published industry practice — checks each against its primary source, and verifies the design conforms or records the deviation. Use for "does this follow the standard", "RFC compliance", "check against best practice", or as part of /board-review.
---

# Standards Review

Runs on the **plan**, before any code or cluster change, and asks one question: *where an external
standard or published practice governs this change, does the design conform to it, or say why it
does not?*

"External" means a source the team does not control and can cite: an RFC, a W3C, ISO, IEEE or
POSIX document, a protocol or format specification, a compliance framework, or a body's published
practice (NIST, OWASP, CIS, CNCF, the Kubernetes API conventions). The team's own rules
(`code-standards`, `CLAUDE.md`) are not in scope.

**Do NOT** edit the plan, code, or cluster. Verify, then propose amendments.

A board member of `/board-review` in both modes. **Model routing:** `opus`. A misread MUST or a
wrong section number costs more than the review saves.

## Mode detection

**Platform mode** when the plan contains any of: `namespace`, `Helm`, `cluster`, `vcluster`,
`NetworkPolicy`, `StorageClass`, `Ingress`, `kustomize`, `GitOps`, or comes from `platform/` or a
platform-prefixed `todo/`. **Codebase mode** otherwise. State it: `> Mode: Platform` or
`> Mode: Codebase`.

## Lane boundaries

| Question | Owner |
|---|---|
| Can the design be attacked? Is there an exploit path? | `/security-review`, `/platform-security-review` |
| Is the service split, data ownership, or topology right? | `/codebase-arch-review` |
| Does the code follow the team's own style and the ladder? | `/code-standards` |
| Does a cited spec, RFC, or published practice permit or require this design? | **this skill** |

A protocol that is both (OAuth, OIDC, TLS) splits cleanly: you check that the design follows the
spec, and the security reviewer checks that following it is safe. Raise a spec deviation once, as
yours. If the deviation is itself exploitable, add `→ security-review` to the issue line and stop.

## Subagent mode

When run inside `/board-review`, the orchestrator provides `Plan file:` and `Output file:` (for
example `todo/review/<slug>/round-N-st.md`). If given an output path, load
`references/subagent-protocol.md` in the `board-review` skill directory and follow it.

Checkpoints: the register (Step 1), then each of Steps 2 to 4. **Priority hierarchy.** MUST-level
conformance > currency of cited standards > undocumented deviations > industry practice.

---

## Step 1: Build the standards register

List every external standard the plan implements, consumes, or departs from. Take them from the
plan's text and from what its design implies. A plan that builds an HTTP API implies HTTP
semantics, a media type, an error format, and a time format, even when it names none of them.

| Mode | Look for |
|---|---|
| Codebase | Wire protocols and API contracts, file and data formats, auth and crypto schemes, identifiers, time and character encodings, versioning schemes, accessibility, packaging conventions, compliance frameworks |
| Platform | Kubernetes API versions and deprecation policy, CNI, CSI, CRI, and OCI specs, Helm and image conventions, CIS and NIST hardening baselines, RFCs behind the protocols the cluster speaks |

One row per standard:

| Standard | Version and status | Where the plan relies on it | Named in plan? |
|---|---|---|---|

A standard the design needs and the plan never names is the commonest gap. Mark it `no`. Cap the
register at 12 rows: keep the rows whose violation would break interoperability or a compliance
obligation, and record how many you left out.

## Step 2: Verify each row against its primary source

Never state a requirement, section number, or status from memory. Fetch the primary text
(rfc-editor.org, w3.org, the specification's own repository, the publishing body) and record the
exact section, the requirement level, and the document's current status.

- **Requirement level.** In an RFC, MUST, MUST NOT, REQUIRED, SHOULD, and MAY carry their
  RFC 2119 and RFC 8174 meaning only in capitals. Other specifications use their own conformance
  language. Quote it.
- **Currency.** Check for `Obsoleted by` and `Updated by` (RFC 7231 is obsolete: RFC 9110 replaced
  it). Flag a draft cited as a standard, a withdrawn or superseded document, and a version the
  ecosystem has left.
- **Unreachable source.** Mark the row `unverified — treat as an assumption`. Never mark it
  confirmed.

Route a batch of claims you cannot fetch within your own budget to a `research` subagent in
Verification mode, at most 4 claims per dispatch.

## Step 3: Check conformance

Give every verified row one result:

| Result | Meaning | Severity |
|---|---|---|
| Conforms | The design satisfies the requirement | none |
| Documented deviation | The plan departs, states the reason, and states who is affected | none, note it |
| Undocumented deviation | The plan departs and says nothing | MUST-level: `blocking` if the interface is external or the standard is mandated. SHOULD-level: `judgement-call` |
| Not addressed | A requirement applies and the plan is silent | By requirement level, as above |

"Mandated" means required by project policy, contract, regulation, or the platform the change
ships onto.

Resolve an undocumented deviation one of two ways: conform, or record the deviation (reason,
consequence, who is affected) under `## Key Decisions`. Write it as a `### Decision:` with those
two options, and recommend conforming unless the deviation buys something named.

## Step 4: Industry practice, where no formal standard governs

Rank each source by authority and state the rank in the finding.

| Level | Source | Finding weight |
|---|---|---|
| 1 | Normative standard: RFC (STD, BCP, Proposed Standard), ISO/IEC, IEEE, POSIX, W3C Recommendation, WHATWG Living Standard | Step 3 severity |
| 2 | Body guidance: NIST SP, OWASP ASVS, CIS Benchmark, Kubernetes API conventions, a format's own specification | Warning when the plan departs without a reason |
| 3 | Widely adopted practice: SRE guidance, twelve-factor, a vendor reference architecture | `## Opportunities` only |
| 4 | Opinion: a blog post, a talk, "everyone does it" | Never a finding |

---

## Required outputs

| Output | Content |
|---|---|
| Standards register | One row per standard: version and status, section, requirement level, result |
| Plan amendments | Per accepted finding, the location, the current text, and the replacement. Example: "Key Decisions: add `Timestamps are RFC 3339 UTC. The v1 Unix-seconds field stays for backward compatibility.`" |
| Opportunities | Level 3 practice, and anything conforming but improvable |
| NOT in scope | Standards considered and ruled out, one line each |

**Status.** `FAIL` names an unresolved MUST-level deviation that no amendment fixes. `PASS WITH
WARNINGS` covers undocumented SHOULD-level deviations, and any row the design rests on that stays
unverified. Otherwise `PASS`. A deviation fixed by an amendment is not a failure.

```
Standards Review complete — Mode: Codebase | Platform
─────────────────────────────────────────────────────
Register:      N standards (named in plan: N, implied: N, omitted by cap: N)
Verified:      N against source · unverified: N · obsolete or superseded cited: N
Results:       conforms N · documented deviation N · undocumented N (MUST N, SHOULD N)
─────────────────────────────────────────────────────
Status: PASS | PASS WITH WARNINGS | FAIL
```
