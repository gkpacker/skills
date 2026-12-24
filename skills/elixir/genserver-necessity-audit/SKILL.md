---
name: genserver-necessity-audit
description: "Evaluate whether an Elixir GenServer needs a dedicated process and serialized mailbox. Use for stateless servers, pure calculations in callbacks or unrelated callers waiting on one process."
---

# GenServer Necessity Audit

Read AGENTS.md, CLAUDE.md and the applicable project rules. Report by default. Edit only on an implementation request or in audit-tree apply mode.

Narrow this search to the requested area.

```sh
rg -n 'use GenServer|GenServer\.(call|cast|start_link)|def handle_(call|cast|info)' lib
```

1. Find the reason for the process. Trace mutable state, resource ownership, sequential decisions, fault isolation, timers and lifecycle. A server with little state may still own a socket or enforce an ordering guarantee.
2. Compare two independent callers and two operations on the same key. Map synchronous work held inside callbacks, downstream waits and state transitions. Verify whether ordering is required globally, per entity or only during a short decision.
3. Consider a direct function for pure work, moving computation outside a state transition or partitioning independent owners. Check the impact on links, cancellation, ordering, atomicity and failure recovery. Do not introduce tasks or ETS without a concrete need.

Report the process and call sites, required guarantees, actual or hypothetical contention, smallest alternative and a concurrency check. Send measured mailbox growth to `process-pressure-audit`.
