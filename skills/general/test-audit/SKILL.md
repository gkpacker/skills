---
name: test-audit
description: "Audit behavioral test coverage for a feature or diff. Use to find missing scenarios, weak assertions and tests that pass when the behavior breaks, even without mutation tooling."
---

# Test Audit

Read AGENTS.md, CLAUDE.md and the applicable project rules. Report by default. Edit only on an implementation request or in audit-tree apply mode.

1. Start with the user-visible contract and the changed decisions. Build a matrix of entrypoint, input, expected result, effects, forbidden effects and the test that observes them. Include a boundary and a refusal where applicable.
2. Read setup, action and assertions together. Trace whether the test reaches the intended branch and whether expected values come independently from the requirement. A status code alone rarely proves a write or its absence.
3. Identify a plausible wrong implementation that still satisfies each weak assertion. For a queued operation, assert the enqueue and relevant arguments at the producer boundary. Check execution separately in the worker's tests.
4. Locate the cheapest reliable layer for each gap. Keep transport tests for translation and integration tests for real constraints. Check whether CI selects the test. Send surviving mutation reports to `mutation-coverage-audit`.

Report the behavior, source and test locations, uncovered counterexample, proposed assertion and any unverified assumptions. Rank by user harm rather than line coverage.
