---
name: twelve-factor-standards
description: Audit or design deployable applications using the original twelve factors, distinguishing core principles from optional Kubernetes implementations and later operational extensions.
license: MIT
---

# Twelve-Factor Applications

Assess deployment and operation using the original twelve factors. Distinguish the methodology
from local Kubernetes preferences and later extensions. Preserve the existing platform unless a
concrete requirement justifies changing it. This is an audit/design guide, not a mandate to
install a particular stack.

## Audit

Read affected source, configuration, packaging, deployment definitions, and operating requirements.
For each applicable factor record evidence, the concrete consequence of any gap, and the smallest
adequate improvement. Mark nonapplicable or unverifiable dimensions explicitly. Classify impact
rather than treating every deviation as a release blocker.

| Factor | Principle to verify |
|---|---|
| I. Codebase | A versioned codebase supports multiple deployments; monorepo services can retain independent release boundaries. |
| II. Dependencies | Declare and isolate dependencies; include needed runtime tools and reproducible versions. |
| III. Config | Deployment-varying configuration is separated from code and supplied by the environment; keep secrets out of source. |
| IV. Backing services | Access backing services as attached resources with explicit connection configuration. |
| V. Build/release/run | Separate artifact creation, configuration of a release, and execution; identify immutable releases. |
| VI. Processes | Correctness must not depend on state surviving in a particular process or its filesystem. |
| VII. Port binding | A network service exports its interface without depending on an undeclared host web server. |
| VIII. Concurrency | Process types can scale independently where required. |
| IX. Disposability | Startup and shutdown meet operational needs; handle interruption without corrupting work. |
| X. Dev/prod parity | Minimize meaningful differences in backing services, workflow, and versions. |
| XI. Logs | Emit event streams for the environment to collect and route. |
| XII. Admin processes | Run administrative work with the relevant release's code, config, and dependencies. |

Temporary in-process or filesystem caching is compatible with factor VI when correctness does not
assume availability on a future request/job. Required durable state and session continuity belong
in an appropriate backing service. Do not ban all local caching.

The original methodology recommends environment variables for configuration; configuration files
mounted by an orchestrator are a common adaptation. State that distinction rather than calling
all committed deployment configuration a defect. Avoid embedding deployment secrets in artifacts.

Report in this shape. Status is ✅ compliant, ⚠️ partial, ❌ deviation, or n/a for a factor that does
not apply or cannot be verified. Group findings by impact, and name the smallest change that fixes
each.

```
## 12-Factor Audit: <service-name>

| # | Factor | Status | Finding |
|---|--------|--------|---------|
| III | Config | ❌ | DATABASE_URL hardcoded in app.py:14 |

### Critical violations
[Factor III] Config — fix: move DATABASE_URL to an environment variable, validate at startup

### Recommendations
```

Read [references/twelve-factor-examples.md](references/twelve-factor-examples.md) only for applicable
examples. They illustrate implementations; evaluate them against the workload and actual platform.
The original factors are documented at https://12factor.net/.

## Kubernetes application

Map requirements to existing primitives: deployments/jobs for execution, services for discovery,
configuration/secret delivery, probes for meaningful health, and storage for durability. Choose
resources, replicas, autoscaling, disruption budgets, draining, and migration execution based on
measured needs. HPA/KEDA, a `preStop` sleep, a specific secret product, and Kubernetes Jobs are
choices, not universal twelve-factor requirements. `containerPort` describes a port; the process
must actually bind it.

Common implementations. Each is a choice for the workload, not a requirement:

| # | Factor | Kubernetes / cloud-native implementation |
|---|--------|------------------------------------------|
| I | Codebase | One repo, one OCI image; a GitOps repo for the many deploys |
| II | Dependencies | `Dockerfile` plus lockfile; Trivy or Grype CVE scanning in CI |
| III | Config | `ConfigMap` for non-sensitive values; External Secrets Operator or an equivalent for sensitive ones |
| IV | Backing services | `Service` DNS names; Helm or Operators for databases |
| V | Build/release/run | CI pipeline, immutable OCI image, ArgoCD or Flux |
| VI | Processes | Stateless `Deployment` pods; `StatefulSet` only for stateful services |
| VII | Port binding | Container `port`, `Service`, and Ingress or Gateway API |
| VIII | Concurrency | `Deployment.replicas` with HPA or KEDA |
| IX | Disposability | Liveness, readiness, and startup probes; `preStop` hook; PDB |
| X | Dev/prod parity | The same OCI image promoted through environments; Kind or k3d locally |
| XI | Logs | stdout, Fluent Bit DaemonSet, Loki or Elastic; OTel Collector |
| XII | Admin processes | `Job`, `CronJob`, or init containers using the same image |

Use a repository's deployment skill when applying changes is requested and authorized. This audit
does not authorize cluster mutation, dependency installation, or production release.

## Additional operational concerns

API contracts, telemetry, authentication/authorization, security, and data governance may extend
the original factors. Label them as additional requirements and evaluate applicability rather
than renumbering local preferences into universal compliance rules.

Use `python-patterns` for Python implementation, `k8s-deploy` for requested Kubernetes work, and
`security-review` for an adversarial audit when needed and available. Do not load every related
skill for a narrow config review.

Report findings by impact with locations, evidence, and fixes; separate original-factor deviations,
local-policy requirements, and optional platform improvements. State validation and coverage gaps.

## Pre-ship checklist

Check each item that applies to the workload and mark the rest n/a. Items marked Additional are
local policy, not original factors.

- [ ] **I** One codebase, one deployable unit; no environment-specific repos
- [ ] **II** Lockfile committed; base image pinned to a digest; CVE scan in CI
- [ ] **III** No hardcoded secrets; config validated at startup; sensitive values from a secret manager or the orchestrator
- [ ] **IV** No environment-conditional backing-service logic; services reached by URL from config
- [ ] **V** Image built once in CI and promoted unchanged; no runtime package install
- [ ] **VI** Stateless processes; session and upload state in a backing service
- [ ] **VII** Port configurable by environment variable; web server is a dependency
- [ ] **VIII** Web and worker processes separate; autoscaling configured where load varies
- [ ] **IX** SIGTERM handled; drain and grace period fit the longest request; PDB where availability requires it
- [ ] **X** Same database engine and version in dev and prod; same image across environments
- [ ] **XI** Structured JSON to stdout; no PII
- [ ] **XII** Migrations run as a separate step, not at startup; admin tasks use the same image and config
- [ ] **Additional** API contract written before implementation
- [ ] **Additional** Tracing and metrics exported (OTel, Prometheus)
- [ ] **Additional** `/healthz`, `/readyz`, and `/metrics` present
- [ ] **Additional** Auth verified per request in the service layer, not only at the gateway
