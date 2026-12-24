---
name: cache-efficiency-audit
description: Test cache freshness, invalidation, TTL cleanup and duplicate loads under concurrent misses. Use for cache effectiveness and isolation.
---

# Cache Efficiency Audit

Read AGENTS.md, CLAUDE.md and the applicable rules. Follow the [measurement protocol](../runtime-regression-audit/SKILL.md). Default to a report. Edit only with implementation authority.

Find the caches with `rg -n ':ets\.new|:persistent_term|Cachex|Nebulex|ConCache|Cache\.(get|put|fetch)|ttl' lib config`.

- Establish the owner, key dimensions, TTL, negative entries and invalidation path. Check tenant, currency, locale and authorization where they affect data. Do not inspect live values or clear shared caches.
- Exercise an isolated instance: a separate server and table name, no shared invalidation subscription, an injected clock and a counted synthetic fetch, using whatever options the cache offers for these. Check the table name is unused first. Pass the matching clock, TTL, server and table to reads. Stop the isolated owner in `after`. Report a cache that cannot be isolated as a proof gap.
- Compare cold reads, repeated hits, reads exactly at expiry, invalidation and a sweep with a synchronous barrier. For a miss burst hold the first fetch until other clients arrive, release all with a bounded timeout, then count upstream calls. Verify that a stale in-flight read cannot restore an invalidated entry.

Report requests, upstream loads and cleanup separately. Distinguish synthetic hits from an observed hit ratio. Recommend coalescing only where concurrent identical misses and their cost are established.
