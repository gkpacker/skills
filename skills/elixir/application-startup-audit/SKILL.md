---
name: application-startup-audit
description: Measure dev application startup, distinguishing compile and asset work, supervision, first listener and first usable request.
---

# Application Startup Audit

Read AGENTS.md, CLAUDE.md and the applicable rules. Follow the [measurement protocol](../runtime-regression-audit/SKILL.md). Default to a report. Edit only with implementation authority.

- Find the dev start command and the port this checkout uses. If already listening, use uptime and logs only and report the unobserved boot. Never restart another session's app. For an owned start, record a monotonic timestamp immediately before the start command (`mix phx.server` or the project's wrapper) and poll loopback on the resolved port at a documented interval with a deadline.
- Record whether deps and app builds are warm, scheduler limits, concurrent work, first TCP accept, first successful local request and, when the project has it, Tidewave availability as separate milestones. Confirm the checkout from inside the VM (`project_eval` or IEx). A proxy may come up before Phoenix. Do not count time spent writing commands as startup.
- Inspect existing startup logs, the application module (`rg -n 'use Application' lib`), supervision order and watcher output. Attribute phase duration only to timed boundaries. Check `:erlang.memory/0` and aggregate ETS bytes near boot and after warmup. Distinguish dev compiler tables from application caches. Avoid resetting builds or changing supervision as a diagnostic.

Report first-load versus steady-state evidence, unmeasured phases and the next targeted measurement. Avoid extrapolating from dev watchers to release startup.
