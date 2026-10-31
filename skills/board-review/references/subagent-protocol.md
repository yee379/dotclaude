# Board Reviewer Contract

The orchestrator supplies `Plan file:`, the reviewed source revision/snapshot, scope, prior findings,
and a unique `Output file:` such as `todo/review/<slug>/round-1-er.md`.

## Ownership

Read the fixed snapshot and relevant source. Write only the assigned output artifact. Do not edit
the shared plan, source, index, ADRs, or other reviewers' files, even if your standalone skill
normally does so. Return proposed edits for the orchestrator to apply sequentially. Investigate
cross-domain contracts when relevant and name assumptions the excerpt does not establish.

## Output

Create the artifact with these headings, then update it as meaningful checkpoints finish:

```markdown
## Summary
_(written last)_

## Issues
_(in progress)_

## Opportunities
_(in progress)_

## Decisions Required
_(in progress)_

## Amendments
_(in progress)_

## Status
IN PROGRESS
```

Use stable finding IDs. Each confirmed issue gives location, trigger/preconditions, concrete
impact, evidence, and a proposed fix. Use `Severity: blocking` for a demonstrated blocker under
the applicable review policy so existing summary helpers can recognize it. Keep unverified leads
and coverage gaps separate from confirmed vulnerabilities; add a section when needed.

Opportunities are optional improvements, not review blockers. For consequential decisions lacking
authorization/evidence, use `### Decision:` entries with options and a recommendation. Do not ask
the user directly from a reviewer. Continue independent analysis; an assumption is not approval.

`## Amendments` contains **proposed** patches, not claims that you edited the plan. Tag proposals
`design:` when they change intended behavior or feasibility and `precision:` for factual/textual
corrections without behavior change. Name the finding each closes. The orchestrator decides
verification from impact and affected contracts, not amendment count alone.

## Completion

Write the final summary and replace the first Status value only after completing the assigned
scope. Use exactly `PASS`, `PASS WITH WARNINGS`, or `FAIL`; retain `IN PROGRESS` if interrupted.
Use FAIL for an unresolved blocker or missing required evidence preventing clearance. Use warnings
for nonblocking findings and clearly stated limits. Do not leave duplicate Status headings.

Distinguish static analysis from executed checks. A clean review is valid. Preserve evidence and
prior finding resolutions so the orchestrator can retain a complete round history.
