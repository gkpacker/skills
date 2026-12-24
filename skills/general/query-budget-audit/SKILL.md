---
name: query-budget-audit
description: Set or review executable query-count limits for operations that grow with tenants, periods or result rows. Use after identifying a costly read or when a regression test lacks a scaling check.
---

# Query Budget Audit

Read `AGENTS.md`, `CLAUDE.md` and the applicable rules. Default to a report. In an audit tree, ask the coordinator for measurements.

Pick an operation whose output and SQL growth can both be observed. Follow [runtime-query-audit](../runtime-query-audit/SKILL.md) for discovery and the project’s database testing conventions for regression guards.

1. Identify the counted boundary (GraphQL execution, context call, background job or one window), the source of each read, fixed setup, and the growth dimension. Explain legitimate costs such as one transaction per window or one write per changed row. A warm cache hiding all reads is a different scenario.
2. Capture queries with a scoped driver hook or the project’s query counter. Prepare fixtures before capture, then execute and assert the result inside the capture. Count the caller chain. Await tasks and account separately for detached work. Keep raw statements out of reports. Count exact repeats only for a read-only operation.
3. Compare a single item with many distinct items in the same batch, holding dates, flags, actor and loaded associations fixed. Include empty input, and test just above a chunk boundary when chunking is intended. For a first rollup build compare one populated week with ten. A retry that only reads existing rows has its own budget.
4. Derive a ceiling from the operations required, or assert the query delta between fixtures. A constant count with missing rows fails parity. Verify the old path breaches the guard where available. Keep wall-clock assertions out of count tests. See the [Elixir notes](references/elixir.md) for Ecto capture.

Report the call site, fixture dimensions, observed counts, expected growth and surviving gaps. A count reduction needs separate timing evidence.
