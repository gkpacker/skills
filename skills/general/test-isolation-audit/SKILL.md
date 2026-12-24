---
name: test-isolation-audit
description: "Audit tests for shared mutable state, hidden setup dependencies and parallel interference. Use when cases pass alone but fail together."
---

# Test Isolation Audit

Read AGENTS.md, CLAUDE.md and the applicable project rules. Report by default. Edit only on an implementation request or in audit-tree apply mode.

1. Inventory shared database rows, singletons, environment overrides, clocks, caches, files, ports and background workers. Map each write to its cleanup and every case reading the same resource.
2. Trace setup failure, assertion failure, timeout and asynchronous teardown. Check for detached tasks still writing after rollback. A per-test database transaction may leave file or process state untouched.
3. Use recorded seeds and logs. When authorized, compare isolated A, isolated B, A then B and B then A with fixed inputs in a private environment. For overlap, use a barrier at the contested operation. Avoid changing shared state or serializing the entire suite.

Report producer and victim locations, resource lifetime, failing order, isolation boundary and deterministic verification. Classify missing reproduction separately from a confirmed leak.
