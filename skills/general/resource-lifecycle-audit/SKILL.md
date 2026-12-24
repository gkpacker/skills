---
name: resource-lifecycle-audit
description: "Audit ownership and release of connections, files, streams, subscriptions, timers and background work. Use for resource leaks, premature release and double cleanup."
---

# Resource Lifecycle Audit

Read AGENTS.md, CLAUDE.md and the applicable project rules. Report by default. Edit only on an implementation request or in audit-tree apply mode.

1. Pick a resource type and trace acquisition, ownership transfer, last use and release. Distinguish borrowed handles, pooled leases and owned resources. Check the library's cleanup guarantees for this version.
2. Follow success, partial initialization, early return, exception, cancellation and timeout. For lazy streams inspect the consumer that stops early. For asynchronous tasks verify cleanup waits for the last user without leaking abandoned work.
3. Compare outstanding handles before and after repeated bounded operations using local fakes or existing metrics. Include a failure after acquisition and a cleanup failure that could mask the original error. Never close shared resources as a probe.

Report the allocation and release sites, responsible owner, failing exit path and a lifecycle assertion. Separate delayed pool reuse from a leak. Use `memory-retention-audit` for retained heap objects.
