---
name: test-design-feedback-audit
description: "Read hard-to-write tests as evidence about the production design. Use when a test needs many doubles, long setup, a database for a calculation, a patched clock or a seam that only tests use."
---

# Test Design Feedback Audit

Read AGENTS.md, CLAUDE.md and the applicable project rules. Report by default. Edit only on an implementation request or in audit-tree apply mode.

A test that is hard to write is the first caller to complain about the design. This audit reports the production change that would make the test simple. It does not propose a more elaborate test helper. In an Elixir project, also read [references/elixir.md](references/elixir.md).

1. Pick one decision with real consequences, such as eligibility, price or a state change. For each of its tests, count what the test must supply to reach the decision: doubles, stored records, clock or environment overrides, and unrelated fields. Separate what the decision reads from what only the path to it requires.
2. Name the pressure, using the table. One signal is a lead. Report it when it also has a cost you can show: a case nobody wrote, a boundary only approximated, or repeated setup across tests.

| The test needs | Question for the design |
|---|---|
| A database or network double to check a rule | Can the rule take values and return a decision, with effects outside it? |
| The current time, or fixtures relative to now | Should the caller pass the time in? |
| Many doubles for one call | Does the function decide, coordinate and translate at once? |
| Several doubles returning each other | Does the subject know the internals of a distant collaborator? |
| A double for code the project owns, with one implementation | Is this a boundary, or an internal step? Can the double move to the real edge? |
| A private function made public, or an option only tests set | Which missing concept should own this behavior? |
| Large records where two fields matter | Can the function accept only what it uses? |

3. Look for the missing cases. List the inputs of the decision and their boundaries, then mark which ones a test reaches. An expensive test explains why boundaries are missing. That gap is the finding with the most value.
4. Propose the smallest production change that every real caller would use, usually a pure function that receives values and returns a decision. Reject a change whose only caller would be a test, a new interface with one implementation, and an extraction that only moves lines. Keep at least one test through the original entrypoint: a tested decision that nobody calls protects nothing.

Do not report a workflow that is only coordination. Integration tests with real storage are the right tool for it.

Report the decision, the test and production locations, the counts from step 1, the missing cases, the proposed signature, the tests that move and those that stay. Send weak assertions to `test-audit`, unrealistic doubles to `mocking-audit` and layer balance to `test-pyramid-audit`. Before a refactor, follow [safe-refactor.md](../audit-tree/references/safe-refactor.md).
