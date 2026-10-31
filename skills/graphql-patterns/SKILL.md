---
name: graphql-patterns
description: GraphQL schema and resolver guidance for contracts, authorization, request-scoped batching, bounded operations, and verification with versioned integration examples.
license: MIT
---

# GraphQL Patterns

Design stable client-facing contracts and predictable resolver behavior. Follow the repository's
schema/error conventions and installed server/client versions. Load only the references relevant
to changed behavior; federation and subscriptions are not requirements for every API.

## Schema and operations

Name fields for domain meaning rather than database columns. Use nullability to express real
contracts and consider null propagation on resolver errors. Use custom scalars only with defined
validation/serialization and client expectations. Read
[references/schema-design.md](references/schema-design.md) for examples.

Paginate expensive or potentially large collections with Relay-style cursor connections and a
maximum page size, unless the project's existing convention differs. Small intrinsically bounded
lists may skip pagination. Keep ordering and cursor semantics
stable; do not promise a totalCount if its cost cannot meet the requirements.

Wrap mutation arguments in an input type and return the mutated object plus an `errors` list in
the payload. Do not throw for validation failures. Where an existing contract already uses standard
GraphQL errors, preserve it for compatibility. Separate expected domain failures from unexpected
server errors. Read
[references/mutations.md](references/mutations.md) and
[references/error-handling.md](references/error-handling.md) as applicable.

## Resolvers and request context

Enforce effective authorization for protected access paths, including alternate parents, bulk
operations, exports, and subscriptions. Centralized service/policy checks may satisfy this without
duplicating checks in every scalar resolver. Read
[references/resolvers.md](references/resolvers.md) when changing resolution/authorization.

Prevent N+1 with batching or suitable queries. DataLoader caches should be request-scoped and
must not cross identities/tenants. Maintain key/result ordering and clear or prime relevant cache
entries after mutations. Read [references/dataloader.md](references/dataloader.md) for a versioned
Apollo example; context setup belongs to the installed server integration.

For subscriptions/federation, read
[references/subscriptions.md](references/subscriptions.md). Scope subscription identity, resource
access, revalidation, and lifecycle; namespacing a topic alone does not authorize access.

## Resource and security controls

Select controls for the deployment's trust/exposure model:

- Bound operation cost, depth, aliases/batches, response size, page size, and execution time where
  they could amplify work. Rate limiting only HTTP requests may miss many operations in one request.
- Authenticate/authorize sensitive actions and bound caller-triggered paid work.
- Consider persisted operations/allowlists for controlled clients. Disable introspection in
  production unless the project's public tooling needs it. Introspection is not an authorization
  boundary.
- Mask internal errors while preserving useful server diagnostics without secrets.
- Cache only with identity/tenant-aware keys and explicit freshness semantics; avoid caching
  personalized results across users.

Use `security-review` when an adversarial audit is requested or needed. Check middleware/package
compatibility before copying depth/complexity examples. Do not prescribe arbitrary limits without
relating them to operation shape and server capacity.

## Verify

Test changed schema contracts, relevant authorization denials, batching/order, pagination edges,
mutation errors, and cancellation/subscription behavior when affected. Run schema/type/build checks
for the installed versions. Clearly label illustrative fragments; complete examples should compile
or run in their declared fixture. Report review scope, executed checks, and remaining gaps.
