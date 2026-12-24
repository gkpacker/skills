---
name: liveview-assigns-audit
description: "Review Phoenix LiveView assign ownership, derived state and HEEx change tracking. Use for stale derived values, unnecessary updates or excessive assign forwarding."
---

# LiveView Assigns Audit

Read AGENTS.md, CLAUDE.md and the applicable project rules. Report by default. Edit only on an implementation request or in audit-tree apply mode.

Narrow this search to the requested area.

```sh
rg -n '\b(assign|assign_new|assign_async|update|stream|handle_async|handle_params)\(|socket\.assigns|\{assigns\}' lib
```

1. Choose one rendered field. Trace its source through disconnected and connected `mount/3`, `handle_params/3`, events, messages, async completion and component updates. Record which callback owns each assign and every transition invalidating derived values.
2. Compare an unrelated event with one that changes a dependency. Check stale copies, repeated computation, direct modification of the assigns map and template-local variables that defeat tracking. Inspect explicit component attributes versus forwarding the entire assigns map.
3. Check intentional snapshots such as form drafts, streams and temporary assigns before removing state. Preserve unsaved edits, loading and error states, navigation and reconnect behavior. Use the change-tracking rules of the installed LiveView version.

Report template and callback locations, dependency chain, reproducing event pair and a rendered-output assertion. Use `liveview-runtime-audit` for actual frame sizes or process work. Static inspection alone cannot quantify rendering cost.
