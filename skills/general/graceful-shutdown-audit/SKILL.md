---
name: graceful-shutdown-audit
description: "Review process termination and application shutdown across web servers, worker pools and long-running consumers. Use for lost or duplicated work during restarts."
---

# Graceful Shutdown Audit

Read AGENTS.md, CLAUDE.md and the applicable project rules. Report by default. Edit only on an implementation request or in audit-tree apply mode.

1. Trace the actual termination signal through the process manager and application. Record readiness removal, stop-accepting point, queue pause, outstanding work, resource closure and hard kill deadline.
2. Compare the available grace period with drain times and sequential cleanup budgets. Check whether new work can arrive after a pool closes, and whether consumers acknowledge work before durable completion.
3. Trace termination before a write, after commit but before acknowledgment, and during cleanup. Check lease expiry, retry and idempotent recovery when shutdown callbacks never run. Include repeated shutdown signals.

Report configuration and handler locations, ordered timeline, unfinished work and deterministic verification using a private process. Never signal shared processes or restart deployed services during discovery.
