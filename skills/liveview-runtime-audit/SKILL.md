---
name: liveview-runtime-audit
description: Measure connected Phoenix LiveView mount, event work, asynchronous result copying and memory recovery. Use for runtime issues beyond component design.
---

# LiveView Runtime Audit

Read AGENTS.md, CLAUDE.md and the applicable rules. Follow the [measurement protocol](../runtime-regression-audit/SKILL.md). Default to a report. Edit only with implementation authority.

- With the local dev app and an isolated browser using a seeded account, record the route, connected mount, a reversible event and navigation away. Inspect aggregate `Process.info(pid, [:memory, :reductions, :message_queue_len])` values. Depending on the Phoenix version, `:proc_lib.translate_initial_call(pid)` may show the view's `:mount/3`. Correlate with the new PID and verify exit. Avoid reading socket state.
- Compare the same PID at equivalent points after completion, idle and hibernation. Track async work separately. Measure actual WebSocket frame lengths when available. Page HTML, encoded chart data and BEAM heap sizes have different units and owners.
- Trace each async load (`start_async`, `assign_async` or the project's own loader) and the result the view receives in `handle_async/3`. Inspect whether a page struct travels with fields it already contains. Compare synthetic messages before and after a process boundary using `:erts_debug.size/1 * :erlang.system_info(:wordsize)` on the receiving side. Verify all derived fields, loading, stale result handling and existing UI behavior.

Report the measured lifecycle and distinguish a temporary heap peak from retained state. Route sustained growth to `memory-retention-audit`.
