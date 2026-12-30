---
name: mocking-audit
description: "Review mocks, spies, stubs and fakes for unrealistic responses and tests coupled to call sequences. Use when refactors break tests despite unchanged behavior."
---

# Mocking Audit

Read AGENTS.md, CLAUDE.md and the applicable project rules. Report by default. Edit only on an implementation request or in audit-tree apply mode.

1. Identify the subject and every replaced boundary. Compare the double's inputs, outputs, errors, timing and state transitions with the actual interface and a maintained fixture or integration test.
2. Trace a false positive. A stub may accept any tenant, skip serialization or return a success shape the real collaborator never produces. Check whether the test would still pass if the required result were discarded.
3. Classify each doubled call as a query or a command. A query returns data: stub it, and make the answer depend on the arguments that matter. A command changes something outside the subject: expect it, with its exact count and arguments. Flag an expectation on a repeated or reordered query, and a stub that hides a lost or duplicated command.
4. Ask who owns the replaced interface. For a third-party API, prefer a thin adapter the project owns: double the adapter, and test the adapter itself against the real protocol or a captured response. For a project module with one implementation, check whether the test can run it and place the double at the network edge.
5. Trace a false negative. Would reordering independent reads or batching calls break expectations? Preserve interaction assertions when the interaction is itself the contract, such as exactly one enqueue or no charge on rejection.

In an Elixir project, also read [references/elixir.md](references/elixir.md). Send a test that needs many doubles to `test-design-feedback-audit`.

Report test and collaborator locations, mismatch, observable risk, narrower double or real local implementation and a contract check. Never replace isolated doubles with live provider calls during discovery.
