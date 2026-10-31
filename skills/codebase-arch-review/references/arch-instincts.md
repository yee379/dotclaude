# Architecture Heuristics

Use these as questions tied to evidence, not universal rules or a numerical score.

- Does a familiar existing capability meet the requirement with less operational burden?
- What fails together, and what is the worst credible blast radius?
- How costly is reversal, including stored data, consumers, and operating procedures?
- Does team ownership support the proposed boundaries and support obligations?
- Is complexity required by the domain, or introduced by the design itself?
- Where is authoritative data, and what consistency/latency contract does its location imply?
- Can incremental delivery preserve compatibility? If a cutover is appropriate, is its window,
  verification, and recovery plan explicit?
- Can maintainers understand and operate the system with the available documentation and signals?

Configuration and topology changes can be costly to reverse; do not assume they are cheap merely
because they contain little code. Technical services and domain services can both be valid when
their contracts, ownership, and failure behavior fit the actual requirements.
