# Platform Board Configuration

Use available delegation and inherit the session model unless an authorized routing policy says
otherwise. All reviewers follow [subagent-protocol.md](subagent-protocol.md): a fixed snapshot,
separate findings artifacts, and proposed amendments for the single writer.

| Reviewer | Code | Include when | Main inputs |
|---|---|---|---|
| codebase-arch-review (platform mode) | pa | Topology, storage, tenancy, boundaries, or failure domains change. | Goals, topology, constraints, ownership. |
| platform-capacity-review | cr | CPU, memory, storage, quotas, networking, or control-plane consumption changes. | Measured capacity, demand, growth, placement. |
| platform-security-review | ps | RBAC, policy, secrets, workloads, identity, or exposure changes. | Topology, security posture, affected trust boundaries. |
| platform-ops-review | po | Failure modes, rollout/recovery, monitoring, or support obligations change. | Operational requirements, rollout, runbooks. |
| platform-eng-review | pe | Manifests, charts, resources, CI/CD, or apply sequencing change. | Design, manifests, implementation/verification plan. |
| doc-review | dc | Operator/user docs, config, commands, ADRs, or runbooks change. | Intended behavior and affected surfaces. |

Provide the complete snapshot path and source revision alongside focused excerpts. Do not assume
capacity/config-only changes are harmless: resource reductions or policy edits can require review.
Record domain omissions and missing evidence. Live inspection/apply is bounded by the authorized
target and scope; board invocation does not authorize deployment.

Verdicts, reruns, artifact retention, and task transitions are defined once in
`board-review/SKILL.md`. Standalone member instructions to edit plans, write ADRs, or update the
index are proposals only inside the board.
