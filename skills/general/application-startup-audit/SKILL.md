---
name: application-startup-audit
description: Measure dev application startup, distinguishing compile and asset work, service initialization, first listener and first usable request.
---

# Application Startup Audit

Read AGENTS.md, CLAUDE.md and the applicable rules. Follow the [measurement protocol](../runtime-regression-audit/SKILL.md). Default to a report. Edit only with implementation authority.

- Identify the checkout and port. If already running, use uptime and logs and mark boot unobserved. Never restart another session’s app. For an authorized start, record monotonic time before the documented command and poll loopback at a fixed interval with a deadline.
- Record cache warmth, resource limits, concurrent work, first TCP accept and first usable request separately. Confirm process identity behind any proxy. Distinguish dependency initialization, compilation, watchers and application caches using timed boundaries. Compare memory near boot and after warmup.
- Avoid resetting builds or changing startup order as a diagnostic. See the [Elixir notes](references/elixir.md) for Phoenix milestones.

Report first-load versus steady-state evidence, unmeasured phases and the next targeted measurement. Avoid extrapolating from dev watchers to release startup.
