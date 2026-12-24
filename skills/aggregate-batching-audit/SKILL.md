---
name: aggregate-batching-audit
description: Find repeated aggregate queries over adjacent periods or categories and check grouped replacements against per-period results. Use for periodic summaries, trend lines and comparisons.
---

# Aggregate Batching Audit

Read `AGENTS.md`, `CLAUDE.md` and the applicable rules. Default to a report. In an audit tree, ask the coordinator for measurements.

Find aggregates called once per period or group, for example with `rg -n 'Repo\.aggregate|sum\(|group_by|Date\.range|Enum\.map.*(month|period|week)' lib`. Follow the repository rules for tenant scoping, record visibility and reporting basis, and `composable-queries` when installed.

1. Trace the loop and write down each range and filter. Compare a bounded grouped read, conditional aggregates or an in-memory derivation over one bounded range. Disjoint periods can share a scan. Overlapping intervals may require the same row in multiple buckets. Preserve the original requested order and repeated keys.
2. Find the module that owns period boundaries and use it. A calendar truncation can move rows across boundaries when periods are custom (fiscal, fixed-day or business-day). Preserve endpoint inclusion, timezone, refunds, partial amounts, signs, exclusions, currency and Decimal precision. Keep scoped filters before aggregation and avoid multiplying amounts through a many-side join.
3. Preserve missing buckets, nulls, zeroes, ties and limits per bucket. A global top five loses entries required by individual periods. A yearly top five computed from truncated monthly lists can also lose a winner.
4. Compare each result against the prior single-period path on fixed inputs with gaps, a year boundary, a record manually assigned to another period and a refund. Check first/last eligible days and an empty request. Use [query-budget-audit](../query-budget-audit/SKILL.md) to show how reads grow with periods. Inspect transferred rows and plans if batching expands the scan.

Report the original query multiplier, proposed grouping keys, parity evidence, query growth and any trade-off in memory or database work.
