---
name: database-maintenance-audit
description: Investigate recurring database maintenance costs, including Oban pruning, cleanup scans, locks and retention backlog. Use for maintenance load that can distort application latency.
---

# Database Maintenance Audit

Read `AGENTS.md`, `CLAUDE.md` and the applicable rules. Default to a report. In an audit tree, ask the coordinator for measurements.

Identify the job or plugin, execution role, interval, batch limit and retention policy. Compare production configuration in `config/runtime.exs` with the locked dependency. For Oban inspect `prune_jobs` in the configured engine. The Basic engine can prune completed rows by `scheduled_at`, while cancellation and discard use their own timestamps. Confirm the installed predicates, queue filter, cutoff and limit before evaluating an index.

- Separate work per run, rows eligible, rows actually removed, growth per interval, oldest eligible age and overlapping worker retries. Estimate whether the configured capacity can clear incoming work. Distinguish lock wait, storage pressure, row churn and plan cost. Correlation with user-facing p95 needs matching windows and independent evidence.
- Review existing valid indexes, partial predicates, stale statistics and write amplification. Follow [query-plan-audit](../query-plan-audit/SKILL.md) and the project's migration safety rules. Compare the complete bounded candidate selection under matched distributions, including empty and backlogged cases. A single expensive-looking plan node cannot justify an index.
- Use authorized read-only diagnostics. Never run a pruning job, mutate production, or execute `EXPLAIN ANALYZE` on a write during discovery. A read-only candidate probe leaves deletion time unmeasured. Preserve retention guarantees and any dependent deduplication or support history.

Report the engine path, measured frequency, backlog trend, competing explanations, testable candidate and post-release checks. Leave production maintenance and schedule changes outside the audit.
