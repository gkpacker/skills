---
name: transaction-boundary-audit
description: "Review transaction placement, connection sharing and rollback propagation. Use when a business action spans multiple writes or holds a transaction during slow work."
---

# Transaction Boundary Audit

Read AGENTS.md, CLAUDE.md and the applicable project rules. Report by default. Edit only on an implementation request or in audit-tree apply mode.

1. State which facts must become visible together. Draw the call sequence with transaction start, first write, locks, nested calls, connection changes, savepoints, retries and commit. Verify the framework's actual nesting semantics.
2. Follow a failure after each write. Distinguish returned errors from raised exceptions and explicit rollbacks. Check whether a caught inner error lets the outer transaction commit, or a child task writes on another connection.
3. Identify waits and computation inside the critical section. Before moving a read outside, check whether the decision requires the same locked snapshot. Separate intentionally resumable multi-step workflows from partial writes that violate the invariant.

Report the owning operation, source lines, durable state after each failure, smallest atomic boundary and a test that reads the final state independently. Route nontransactional effects to `post-commit-effects-audit`.
