---
name: incremental-computation-audit
description: Audit overlapping recomputation in time windows, rollups, backfills and retries. Use to reduce repeated aggregation without losing stale-row cleanup or crash recovery.
---

# Incremental Computation Audit

Read `AGENTS.md`, `CLAUDE.md` and the applicable rules. Default to a report. In an audit tree, ask the coordinator for measurements.

Find the derived data: search the source for backfill, rebuild, recompute, refresh, rollup, aggregate and window. Trace the date range, checkpoint and transaction boundary through the facade, worker and persistence owner. For an incremental builder, follow how it picks the newest persisted result, the window order, any widened window start and each downstream rollup build.

1. Draw the inputs and dependent periods for a late, moved or deleted source row. Include both prior and new positions, neighboring periods, periods with custom or non-calendar boundaries and every affected year. Consider changed period configuration, authorization, generated labels, hidden or excluded items and fingerprint definitions.
2. Calculate overlap as input rows reread, periods recomputed, unchanged rows written and SQL per window. Compare precomputed boundaries and narrow projections with incremental state. Prove that the inputs capture every aggregate, including full top-N rankings. A fingerprint tied only to group membership may miss changed amounts.
3. Simulate interruption after each durable write. If resume starts at the newest result, deferring every rollup until the final window can strand earlier periods. Retain bounded transactions, owner rechecks and idempotent retry semantics. Avoid a full-history transaction or unbounded in-memory cache.
4. Compare a single build, split windows and replay over identical fixtures. Exercise a cross-year period, a changed source, an emptied period and a second tenant. Assert deterministic fields, invalidation of enriched values, stable rows and error behavior. Count queries at two data sizes for scaling evidence (`query-budget-audit` in an Elixir project).

Report the smallest safe invalidation scope, restart behavior, expected savings and remaining full reads.
