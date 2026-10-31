# Test Boundaries and Doubles

Use a real implementation when it is cheap, deterministic, and important to the behavior under
test. Replace external systems with fakes/mocks when availability, cost, timing, or isolation makes
that useful. Avoid mocking the domain rule the test claims to verify.

An owned database/payment/client adapter is a legitimate replacement boundary in a higher-level
test. Verify that adapter against its actual protocol/system in appropriate integration or contract
checks. Do not assert arbitrary private call sequences merely because a mock makes them visible.

Pass dependencies where a real resource/ownership boundary warrants it. Do not introduce a factory
or interface solely to make every private helper mockable. SDK-shaped operations can make intent
clear, but a generic transport abstraction can also be valid when it is the contract being tested.

Fakes should implement the relevant semantics, including failures, not only the response shape.
Choose success/failure cases from affected behavior; every mock does not need a mechanically paired
error case if no such error handling is in scope. Restore monkeypatches/overrides after failures.

For a payment flow, assert the required external request or observable charge result and denied
cases; do not only assert that an internal helper was called. Deterministic clocks and random
sources can test time-sensitive rules without sleeping. Never contact a paid/live service merely
because an example includes a client.
