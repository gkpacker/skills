---
name: otp-reliability-audit
description: Audit OTP process reliability. Use for GenServers, supervised tasks, monitors, retries, stale timers, process crashes and shutdown behavior.
---

# OTP Reliability Audit

Read AGENTS.md, CLAUDE.md and the applicable rules. Report by default. Edit only on an implementation request or in audit-tree apply mode. Narrow these starting points to the selected scope.

```sh
rg -n 'use (GenServer|Supervisor)|Task\.(start|async)|Task.Supervisor|Process\.(send_after|cancel_timer)|:erlang.start_timer' lib
rg -n 'handle_(call|info|continue)|_timer\b|def terminate' lib
```

1. Draw the process owner, caller, links, monitors, durable effects and restart strategy. Identify which result can be lost, retried or duplicated after a crash. Distinguish best-effort analytics from durable work.
2. Follow success, timeout, cancellation, replacement, late replies, DOWN and shutdown in mailbox order. A cancelled timer may already have sent its message. Check references across repeated transitions to the same state.
3. Reproduce with a real isolated process, synthetic messages and a synchronous barrier or monitor. Assert both a stale event being ignored and a current event taking effect. Avoid sleeps, external calls and changes to shared supervisors. Document the tested interleaving.

For a live symptom, request [process samples](../process-pressure-audit/SKILL.md) or [Oban queue evidence](../oban-runtime-audit/SKILL.md) before attributing latency to a worker.

Report the owner, caller, evidence, impact, smallest justified change and regression proof. Separate verified findings from candidates and name any checks left to CI.
