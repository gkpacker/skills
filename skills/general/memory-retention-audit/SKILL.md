---
name: memory-retention-audit
description: Investigate sustained memory growth in caches, queues, long-lived sessions, buffers and worker processes. Use for suspected retention after cleanup.
---

# Memory Retention Audit

Read AGENTS.md, CLAUDE.md and applicable rules. Report by default. Edit only on an implementation request or in audit-tree apply mode.

Follow the [measurement protocol](../runtime-regression-audit/SKILL.md). For BEAM probes see the [Elixir notes](references/elixir.md).

1. Identify the retaining object, process or cache, its lifetime, key cardinality and cleanup path. Check cancellation, timeout, disconnect and owner exit. Verify actual deletion after expiry. Check whether a small slice retains a much larger buffer.
2. Warm up the same paths. Compare equal bounded batches of a synthetic operation with an idle control. Sample before work, after work and after expected cleanup. Separate resident memory, live heap, native buffers and queue depth where available.
3. Record restarts, reloads and unrelated traffic. Avoid collecting payloads, heap dumps containing customer data or forcing garbage collection in shared runtimes.
4. Distinguish growth per unique key from repeated work on the same key. A single sample, cold module loading or a temporary allocation peak cannot establish a leak. Verify a suspected fix with the same workload and a deterministic lifecycle assertion such as removal after owner exit. Avoid brittle absolute VM memory thresholds.

Report owner, retention path, workload, units, sample deltas, recovery window and confidence. Separate local results, production evidence and unmeasured risks.
