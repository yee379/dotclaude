---
name: security-review
description: Threat-model and audit changes for reachable security defects, with attack-path evidence, contextual severity, unverified leads, and coverage gaps. Use for requested security reviews and board security passes.
license: MIT
---

# Security Review

Threat-model the requested change and trace plausible attacks through real entrypoints and
controls. Hunt broadly, report precisely. Finding no confirmed defect is valid; do not manufacture
findings to demonstrate effort. Scale depth to the changed trust boundaries and requested scope.

## Scope and evidence

Record the reviewed revision, target, permitted checks, and relevant assumptions. Establish a
known diff base from the PR/history; do not silently substitute an arbitrary last-five-commits
range. Authorization to review is not permission to exploit production, write live data, rotate
credentials, or send information to external scanners.

Load [references/severity-rubric.md](references/severity-rubric.md) before reporting. Confirmed
defects require a location, reachable harmful path, impact, why controls fail, and a concrete fix.
A control you cannot locate is an unverified lead or coverage gap until its absence and harmful
consequence are established. Severity and release gating follow impact and applicable project
policy; not every finding blocks a release.

When a board provides an output path, load `board-review/references/subagent-protocol.md` in the
installed skills directory. Review its fixed snapshot and write only the assigned artifact;
propose amendments rather than changing shared plans or code.

## 1. Frame the threat model and enumerate entrypoints

Load [references/threat-model.md](references/threat-model.md). Identify assets, adversaries,
trust-zone crossings, inherited assumptions, and the most consequential failures. Include hostile
authenticated users as well as anonymous callers; choose adversaries from the actual system.

Enumerate changed or affected HTTP/GraphQL/gRPC routes, consumers, webhooks, jobs, CLI/config/file
inputs, uploads, admin/debug interfaces, inter-service calls, and agent/tool entrypoints. For each,
state reachability, identity, effective authorization, and sensitive operation. A deliberately
public endpoint does not inherently require an authorization check.

## 2. Investigate plausible paths

Load [references/hunt-patterns.md](references/hunt-patterns.md) and run relevant searches, keeping
secret values out of output. A search hit is a lead, not proof. Read the surrounding code and
upstream/downstream controls; record investigated domains and significant omissions.

Use [references/vuln-classes.md](references/vuln-classes.md) for interaction and missing-control
failures that simple searches miss. Apply classes the change triggers; do not label an unreviewed
class an exploitable defect merely because it remains unreviewed.

For consequential candidates, trace untrusted input/identity through the authorization decision
to the sensitive effect, including preconditions and controls checked. Use local tests, synthetic
fixtures, or read-only checks where possible. Live probes require an authorized target and safe
scope; a supposedly nonexistent identifier does not guarantee a write cannot create data.

## 3. Load the applicable domain guidance

| Trigger | Reference |
|---|---|
| Input reaches SQL, shell, paths, templates | [Injection](references/injection-prevention.md) |
| Secret handling or remediation | [Remediation examples](references/remediation-examples.md) |
| JWT/session authentication | [JWT authentication](references/jwt-authentication.md) |
| Ownership, roles, tenancy, escalation | [Authorization model](references/authz-model.md) |
| OAuth/OIDC or federated CI identity | [OAuth/OIDC](references/oauth-oidc-security.md) |
| SAML/SSO | [SAML](references/saml-sso-security.md) |
| WebAuthn/passkeys/recovery | [WebAuthn](references/webauthn-passkey-security.md) |
| API shape, abuse, cost amplification | [API security](references/api-security.md) |
| Browser code/templates/responses | [Client-side security](references/client-side-security.md) |
| Kubernetes RBAC | [RBAC patterns](references/rbac-patterns.md) |
| Service boundaries/workload identity | [Zero trust](references/zero-trust.md) |
| Encryption, signing, passwords, keys | [Cryptographic design](references/crypto-design.md) |
| Sensitive data, retention, external processors | [Data governance](references/data-governance.md) |
| Security events or auditability affected | [Detection and audit](references/detection-audit.md) |
| MCP servers or agent orchestration | [MCP security](references/mcp-security.md) |

Also check relevant dependency/image versions and advisories from authoritative sources. Report
scanner/version limitations. A CVE match needs affected-version and contextual exploitability
triage; an unrun scan is a gap, not a clean result. Do not declare legal obligations or processor
agreements universally required without knowing the actual data, jurisdiction, and policy.

## 4. Report and gate

Separate confirmed findings, unverified leads, coverage gaps, and optional hardening. For each
confirmed finding give severity, location, preconditions, attack path, impact, checked controls,
and concrete remediation. Name a regression check for serious defects. Include reproducible
local evidence without exposing secrets or supplying live destructive payloads.

Use `PASS` when the agreed review scope is complete with no unresolved findings; distinguish
static analysis from executed attack tests. Use `PASS WITH WARNINGS` for nonblocking findings or
coverage limits, listing them. Use `FAIL` for unresolved blockers under the rubric/project gate.
Missing a required review dimension prevents clearance even if no exploit has been confirmed;
state that as incomplete verification, not an invented vulnerability.

Report reviewed scope, checks performed, skipped/unavailable checks, and remaining decisions.
Do not claim exhaustive security or production readiness from a checklist. Re-review affected
paths after fixes; keep accepted risk explicit and attributed to an authorized decision.
