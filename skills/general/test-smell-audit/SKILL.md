---
name: test-smell-audit
description: "Review test maintainability using smells such as Assertion Roulette, Mystery Guest, General Fixture and Conditional Test Logic. Use when failures are difficult to understand."
---

# Test Smell Audit

Read AGENTS.md, CLAUDE.md and the applicable project rules. Report by default. Edit only on an implementation request or in audit-tree apply mode.

1. Pick a test and state the behavior, relevant inputs and expected outcome using the test body alone. Follow shared setup, builders and external files to identify facts the reader had to discover.
2. For Assertion Roulette, predict which failing case a report would identify. For Mystery Guest, trace an unexplained fixture value to the assertion. For General Fixture, identify shared records unrelated to most consumers.
3. Check that the data explains the result. The reader must see why the expected value follows from the input, for example `price: 100, discount: 20` and `80`. Flag an unexplained literal, a value copied from the program's output, and two fields with the same value that the code could swap unnoticed.
4. Read the failure as the person who gets it in CI. Predict the message for a wrong result, or see it with an authorized run against broken code. Flag `expected true, got false`, a timeout with no named event, and a failure in setup that hides the behavior.
5. Inspect branches that can skip assertions, loops without case labels and helpers that duplicate production logic. Keep multiple assertions that jointly describe one result and focused builders that hide irrelevant detail.

Report each test location, concrete diagnosis cost, smaller arrangement or clearer failure message and the proof preserved. Send missing behavior to `test-audit` and leaked state to `test-isolation-audit`.
