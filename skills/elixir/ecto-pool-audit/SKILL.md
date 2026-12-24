---
name: ecto-pool-audit
description: Diagnose Ecto connection pool contention by separating checkout wait from query execution, decoding and application work.
---

# Ecto Pool Audit

Read AGENTS.md, CLAUDE.md and the applicable rules. Follow the [measurement protocol](../runtime-regression-audit/SKILL.md). Default to a report. Edit only with implementation authority.

- Check the running repo configuration with `Keyword.take(MyApp.Repo.config(), [:pool_size, :pool_count, :telemetry_prefix])`. Use the [query probe](../runtime-query-audit/SKILL.md) per caller. Include sample counts for each timing field. Missing queue measurements are unknown.
- Compare serial and small bounded concurrent reads on a seeded tenant or dataset (use the project's repo module). Keep concurrency below the shared pool capacity and stop on errors. Compare wall time, aggregate checkout, query and decoding microseconds at equal volume. Do not add overlapping waits to estimate wall time. Keep idle time separate.
- If checkout dominates, inspect transactions holding connections during non-DB work and duplicate requests. Check database connection limits across all nodes before proposing pool changes. If execution dominates, route to `query-plan-audit`.

Report workload and concurrency limits. A quiet dev pool cannot establish production headroom.
