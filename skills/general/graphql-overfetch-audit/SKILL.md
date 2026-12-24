---
name: graphql-overfetch-audit
description: Review unnecessary resolver, database and downstream work for fields omitted from a GraphQL selection. Use when narrow client queries cost nearly as much as full queries.
---

# GraphQL Overfetch Audit

Read `AGENTS.md`, `CLAUDE.md` and the applicable rules. Default to a report. In an audit tree, ask the coordinator for measurements.

Compare a real client document and a reduced selection through the same GraphQL execution pipeline. Follow the project's owner for operation tests when it has one.

- Map the selected schema fields to resolver calls, DTO construction, Dataloader batches and domain steps. In resolvers that assemble a multi-part payload (dashboard, report, wizard), check which parts are built when the client asks only for metadata, item kinds or a single concrete item. Cached state, item order and required side effects still belong to the operation.
- Inspect the executor’s resolved selection (the Absinthe projection in Elixir), including aliases, repeated selections, named and inline fragments, union types and variable-driven `@skip` or `@include`. Match schema identifiers. Raw query text cannot reliably describe execution. Preserve the complete path when selection information is unavailable.
- Keep authorization, validation, non-null propagation, errors and mutation effects independent of optional output. A hidden input may feed a selected field. Keep schema details at the boundary and pass domain options only where they can skip work.
- Run authorized, denied and empty cases as real operations. Compare the common response subtree, ordering and errors between narrow and wide selections. Include an alias and conditional fragment case. Verify the omitted read with [query-budget-audit](../query-budget-audit/SKILL.md). Check many parents for per-parent lazy loads.

Report the operation and selection shape without variables, each avoided dependency, the query delta, and the contract cases that would block a change.
