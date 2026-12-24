---
name: command-query-separation-audit
description: "Audit command-query separation. Use for reads that mutate state, commands with unrelated projections and surprising behavior when a caller repeats an operation."
---

# Command Query Separation Audit

Read AGENTS.md, CLAUDE.md and the applicable project rules. Report by default. Edit only on an implementation request or in audit-tree apply mode.

1. Classify public operations by the promise made to the caller. Follow helpers and lazy evaluation through persistence, external calls, events and destructive reads. Compare that promise with the effects that observers see.
2. Trace two consecutive calls and a retry after a lost response. Look for a getter that marks an item seen, consumes a token or creates a record. Distinguish transparent caching and instrumentation from observable domain changes.
3. Preserve intentional atomic operations such as dequeue, increment-and-return and compare-and-set. A command can return an identifier, receipt or validation result. Check what splitting it would do to atomicity and snapshot consistency.

Report the operation and caller, visible change, replay outcome and the smallest explicit API with regression cases. Hand duplicate durable effects to `idempotency-audit`.
