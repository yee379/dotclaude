# Plan Consistency Checks

Apply relevant checks while authoring and before handing off a plan. Preserve necessary detail;
remove duplicate policy and stale copied values rather than chasing a line-count target.

- State each normative rule in one authoritative place and reference it elsewhere. When revising
  a contract, search callers and restatements for drift.
- Cite the source/revision for important facts. Date volatile measurements and include a way to
  rederive them. Values may be included where they support reasoning; avoid needless repetition.
- Distinguish requirements from design choices. Give a specific insertion point only when its
  position is required for correctness, compatibility, or security.
- When replacing behavior, inspect relevant old paths and explicitly preserve or intentionally
  change their externally observable contracts. Do not copy every implementation detail into a plan.
- Give delivery slices their real prerequisites and safe intermediate states. Do not promise
  arbitrary ordering where one slice consumes another's output.
- Verify test names, fixtures, and guards before claiming a test establishes behavior. Run safe
  relevant checks where available; label predictions and unrun checks rather than inventing output.
- Scope universal claims to the conditions where they hold. Separate observed, derived, and assumed
  statements. A precise conditional claim is more useful than an absolute slogan.
- Record the actual trade-off for rejected alternatives. Not every reasonable option has a fatal
  flaw, and a preference is not experimental evidence.
- For byte/codepoint-sensitive payloads, use language-appropriate escapes or explicit byte values
  and verify the decoded input. Do not ban non-ASCII prose or assume one escape form fits all formats.
- Check that references, examples, requirements, and verification agree. A brief summary may repeat
  an outcome for readers without becoming another source of normative policy.

Report material corrections and unresolved gaps. Board review is optional unless explicitly
required; these checks also help a task that proceeds directly from Open to implementation.
