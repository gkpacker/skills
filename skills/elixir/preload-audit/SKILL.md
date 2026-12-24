---
name: preload-audit
description: Audit Ecto association loading. Use for preload loops, missed join bindings, oversized association trees, or comparisons of batch preloads with joins. Use runtime-query-audit for general SQL counts.
---

# Preload audit

Read AGENTS.md, CLAUDE.md and the applicable data-access rules. Default to a report. Apply repairs only on an implementation request or in audit-tree apply mode.

## Inventory

Run the source inventory in a separate VM from the repository root; `<skill-dir>` is this skill's directory. Pass paths to narrow it. Never parse repository sources inside the running app.

```sh
elixir <skill-dir>/scripts/sites.exs lib
```

Each line lists location, syntax and top-level associations or helper. Prioritize these candidates.

- `loop` and `helper_loop` mark a repository preload or a function named `preload_*` in a comprehension or inline enumeration callback. Follow the helper to the read. Check already-loaded associations, forced reloads, empty inputs, conditional branches and writes. A list preload usually issues one query per association level with IDs. N+1 requires evidence that query count grows with the parent list.
- `check_join` marks a separate load sharing an association or binding name with a visible join. Compare parent, filters, select fields and soft deletion. A join may filter parents while a separate preload fetches all children. A reporting subquery may select computed fields absent on the ordinary association.
- Review `repo`, `separate`, `joined`, `mixed` and `dynamic` for unused data and high fan-out. Trace nested specs, named captures, aliases, indirect helper calls and joins composed elsewhere manually. The inventory covers literal Elixir syntax and makes no claim about runtime reachability.

## Compare on the same inputs

Use the [runtime query probe](../runtime-query-audit/SKILL.md) on a bounded seeded read. Check `total_queries`, `queries` and `task_queries` with one and multiple parents. Count SQL that the caller awaits, including parallel Ecto tasks. Keep detached processes separate. Capture no SQL, binds or personal data in the report. For a regression test, capture the queries around the operation with the project's query-capture helper or a telemetry handler, excluding fixture setup.

1. Check which fields the caller consumes. A list view may need one association and can skip the rest of the tree. Keep its filters, ordering and page membership.
2. For a matching to-one join, compare `preload([customer: c], customer: c)` with a separate load. Keep optional parents with a left join. For collections, compare transferred rows and decoding cost. Joining two collections can multiply rows. Apply limits to parent IDs before hydrating collections.
3. Compare output and errors, including ordering, missing relations, multiple children, tenant exclusions, soft-deleted or hidden rows, currencies, pagination and totals as applicable. Report a changed order even when sets match. Preserve the contract of shared preload helpers, including empty and multi-tenant scopes. A lower SQL count alone cannot prove faster responses.

Report each finding with caller, scope, measured growth or missing fixture, expected contract, trade-off and test. Separate confirmed N+1, fixed-cost reads and unverified candidates. Use [query-plan-audit](../query-plan-audit/SKILL.md) for database plan questions.

Run the scanner regression tests with `elixir <skill-dir>/scripts/test_sites.exs`. The inventory itself is advisory.
