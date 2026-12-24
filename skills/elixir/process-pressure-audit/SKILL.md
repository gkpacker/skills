---
name: process-pressure-audit
description: Diagnose BEAM mailbox growth, scheduler pressure, reductions and process lifetime under bounded local work.
---

# Process Pressure Audit

Read AGENTS.md, CLAUDE.md and the applicable rules. Follow the [measurement protocol](../runtime-regression-audit/SKILL.md). Default to a report. Edit only with implementation authority.

- Pin a specific process or task. Sample `Process.info(pid, [:message_queue_len, :reductions, :memory])` and `:erlang.statistics(:total_run_queue_lengths_all)` across idle, work and recovery. Record sample interval, scheduler count, elapsed time and operation count. Compare reduction deltas on the same PID.
- Separate synchronous work, DB waits and child tasks. Monitor task completion and sample again after cleanup. Do not enumerate message bodies, trace unrelated PIDs or change scheduler flags in a shared node.
- Repeat fixed batches and check for backlog that survives completion. A short queue spike or high cumulative reductions alone cannot establish saturation. Inspect stale replies and timer lifetimes with `otp-reliability-audit`.

Report the process role, sample count, queue distribution, reduction deltas, peak bytes and post-work state.
