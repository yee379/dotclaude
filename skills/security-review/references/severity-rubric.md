# Security Evidence and Severity

## Reporting channels

- **Confirmed findings:** a location, reachable harmful path, impact/preconditions, why existing
  controls fail, and concrete remediation. Serious findings also name a regression check.
- **Unverified leads:** plausible suspicions without enough evidence; state what was investigated
  and what would settle them. Do not promote uncertainty into a vulnerability severity.
- **Coverage gaps:** required or relevant dimensions that could not be assessed. A missing required
  check can prevent clearance without establishing an exploitable defect.
- **Optional hardening:** improvements without a demonstrated violation of requirements or a
  harmful path. Keep these distinct from blockers.

A missing control is a confirmed finding only after establishing that the control is required,
absent on the effective path, and permits the stated consequence. Public endpoints and controls
implemented in services/middleware are legitimate designs. Code search alone may miss them.

## Severity and gate

Use the repository's established impact/likelihood rubric when available. Otherwise:

| Severity | Meaning |
|---|---|
| blocking | Demonstrated serious harm (such as unauthorized sensitive access, code execution, credential compromise, or material integrity loss) makes proceeding unacceptable under the applicable gate. |
| high | Serious reachable harm needing remediation or an explicit authorized risk decision; state whether project policy blocks it. |
| medium | A meaningful but more limited reachable weakness or required control gap; justify impact and likelihood. |
| low | A concrete minor issue or policy deviation; optional recommendations belong outside confirmed defects. |

Authentication is not inherently a reason to downgrade severity: a valid low-privilege account
may be the intended attacker. State reachability, preconditions, impact, and uncertainty; do not
resolve ambiguity upward by default or escalate through a chain of unsupported assumptions.

Only unresolved blockers stop the board automatically; other severities follow the project's
release policy. Accepted risk must name an authorized decision, not merely a reviewer assumption.
A required review with unresolved evidence remains incomplete even when its findings are only leads.

## Evidence

Every confirmed finding carries:

1. **Location** — `file:line`. A finding without a location is a lead.
2. **Attack path** — who calls what, in order, from an entrypoint enumerated in Step 1.
3. **Why the existing controls fail** — name the control checked and how it is bypassed or absent.
4. **The fix** — which validation, where, allow-listing what. Not "validate input".

For `blocking` and `high`, add a proof sketch (method, path, the field that carries it, the value
class — not a weaponised exploit) and the regression test that must ship with the fix: named,
automated, and failing against the current code. Without it the fix regresses on the next refactor
of that handler.

Cite the relevant source or configuration and trace input/identity to the sensitive effect.
Distinguish reading configuration from testing enforcement. Report executed checks, fixtures,
versions, and target/scope. Never imply that a static read-through is an executed attack test.
Keep secrets and live destructive payloads out of reports.

Tick a checklist box only with a citation showing the control exists, for example
`deps.py:34 require_owner`, applied to all 7 routes in `routers/orders.py`. A bare `[x]`, "looks
fine", and "appears correct" are not evidence. A control you could not verify is reported as
unverified, with what you searched.

## Status

- `PASS`: agreed scope completed without unresolved findings; say whether validation was static,
  executable, or both. This is not a claim that the system is vulnerability-free. Report `PASS`
  only when every Step 1 entrypoint was traced to an authorisation decision, every hunt table in
  `hunt-patterns.md` was run or its omission justified, every applicable class in
  `vuln-classes.md` was answered, and every ticked box carries a citation. A read-through where
  nothing stood out is `PASS WITH WARNINGS`, and the warning names the shallow coverage.
- `PASS WITH WARNINGS`: no unresolved blockers, with nonblocking issues or clearly stated limits.
- `FAIL`: unresolved blockers or incomplete required evidence prevents clearance.

Use the board output protocol when delegated. No issue, score, amendment count, or absent
nonapplicable checklist item alone creates a vulnerability or a release block.
