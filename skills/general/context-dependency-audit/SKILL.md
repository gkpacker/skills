---
name: context-dependency-audit
description: Inspect dependency direction, reciprocal edges and recorded hierarchy debt between domain contexts. Use for dependency cycles, repository bypasses or quantitative DDD coupling reviews.
---

# Context Dependency Audit

Read AGENTS.md, CLAUDE.md and the applicable domain rules. Report findings by default. Apply only on an implementation request or in audit-tree apply mode.

Read the project's boundary and data access rules and any architecture tests that enforce them. Find the recorded dependency inventory (module manifests, architecture test fixtures) and start with it and the working diff. Run from the repository root (`<skill-dir>` is this skill's directory).

```sh
python3 <skill-dir>/scripts/edges.py .context/tmp/edges.json MyApp.Billing MyApp.Orders
git diff origin/main -- <inventory file>
```

The script reads JSON: `{"dependencies": ["A -> B"], "references": [{"reference": "file | caller module | function | target module | call", "count": 1}]}`. `references` (accesses to private modules) is optional. If the project records no inventory, build a scratch one from declared dependencies or the project’s import or build graph (`mix xref trace` in Elixir) and say how you built it.

The report counts declared directed edges, reciprocal pairs, longer strongly connected groups and recorded private access by destination. Counts describe the inventory, not the code. Compare it with the current imports and runtime registrations before certifying a change. Inspect branch changes separately from the base.

For each candidate trace the caller, callee, operation, owning data, transaction, retries and domain decision in source. Separate data contracts, composable queries, infrastructure and literal module references from runtime calls. A reciprocal pair alone does not prove a runtime loop.

Give current and proposed dependency direction, the smallest operation to migrate, caller and rollback tests and expected retired references. Favor one operation that owns a decision over multiple repository delegates. Keep the owning facade and avoid new parallel exports or widened compiler exceptions. Never regenerate a recorded inventory to bless a bypass. Only remove or reduce reviewed entries. Recheck the graph and report remaining debt.
