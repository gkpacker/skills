---
name: query-plan-audit
description: Diagnose PostgreSQL planning and execution costs for measured Ecto reads using EXPLAIN, buffers, cardinality and index evidence.
---

# Query Plan Audit

Read AGENTS.md, CLAUDE.md and the applicable rules. Follow the [measurement protocol](../runtime-regression-audit/SKILL.md). Default to a report. Edit only with implementation authority.

- Start from an expensive Ecto operation identified by [runtime-query-audit](../runtime-query-audit/SKILL.md). Capture only its reviewed read query with the original typed parameters in the same local process. Check joins, tenant constraints, implicit casts, OR branches and pagination. Keep filters sargable: compare the bare indexed column, not a function or cast of it.
- Inspect plain EXPLAIN first. ANALYZE executes SQL. Only use it on bounded, side-effect-free local reads without locks or volatile functions. Keep the params bound. For a reviewed query variable use `MyApp.Repo.query!("EXPLAIN (ANALYZE, BUFFERS, FORMAT JSON, TIMING OFF) " <> sql, params, log: false)`. Extract estimates, actual rows, loops, planning and execution milliseconds, buffer hits, reads and temporary blocks. Omit raw SQL, filters and parameters from output.
- Compare plans with representative cardinalities, warm caches and identical filters. Compare planning overhead with the actual prepared-query path before attributing it to normal traffic. Check the cost of additional indexes on writes. Never infer an index need from a small fixture alone.

Report each query's owner, the evidence and a reversible experiment with a result-parity check.
