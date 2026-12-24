---
name: supervision-tree-audit
description: "Review OTP supervision topology, child lifecycle and restart propagation. Use when a crash restarts unrelated services or leaves dependent children alive with stale state."
---

# Supervision Tree Audit

Read AGENTS.md, CLAUDE.md and the applicable project rules. Report by default. Edit only on an implementation request or in audit-tree apply mode.

Narrow this search to the requested area.

```sh
rg -n '(Dynamic)?Supervisor\.|child_spec|:one_for_|:rest_for_one|restart:|shutdown:|max_restarts:' lib
```

1. Reconstruct the tree from application start, child specs, overrides and dynamically started children. Record start order, dependency direction, registered names, restart policy, shutdown timeout and supervisor restart intensity.
2. Trace normal exit, abnormal exit and repeated startup failure. Apply each child's `:permanent`, `:transient` or `:temporary` policy before comparing `:one_for_one`, `:rest_for_one` and `:one_for_all`. Determine which siblings retain references to replaced processes.
3. Check reverse shutdown order for static children, readiness assumptions and escalation when restart intensity is exceeded. For DynamicSupervisor inspect who recreates children after supervisor replacement. Do not assume static ordering for dynamic children.

Report the subtree, source specs, failure timeline, affected siblings and smallest strategy or ordering change. Propose a private supervisor test with monitors and replacement PIDs. Never terminate a shared child to gather evidence.
