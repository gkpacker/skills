---
name: runtime-regression-audit
description: Compare backend performance on identical inputs in a local Elixir runtime. Use for before/after measurements, regression budgets and coordinating local runtime audits.
---

# Runtime Regression Audit

Read AGENTS.md, CLAUDE.md and the applicable rules. Follow the measurement protocol below. Default to a report. Edit only with implementation authority.

## Measurement protocol

1. In an audit tree, the coordinator owns one local server and schedules probes serially. Auditors request measurements and use the shared evidence. Avoid simultaneous load, compile or telemetry changes. Find this checkout's port and listener, and start the server the way the project documents. Stop only the server you started when the checks end.
2. Evaluate in that runtime (Tidewave `project_eval` when the project has it, otherwise IEx attached to the server). Verify `{File.cwd!(), System.get_env("PORT"), Mix.env(), System.schedulers_online()}` against the checkout. A tool list alone proves no connectivity. If unavailable, report the missing runtime evidence separately. Keep AST parsing out of the app VM.
3. Use synthetic or seeded development fixtures and authorized reads. Treat the dev DB as shared. Never include query text, params, socket assigns, job args, logs with personal data or tokens in reports. Keep changes to handlers, processes and browser sessions scoped to the probe and clean them up. Stop on unexpected effects.
4. Select a user-visible operation and measure the actual entrypoint. Pin actor, tenant, date, locale, currency, flags, loaded associations and data size. Separate cold start from steady state. Warm each path, alternate A/B order, repeat bounded batches, and record sample count, median, spread and units. Run timing separately from heavy diagnostics. Label backend, task, browser and database metrics individually.
5. Verify exact relevant outputs and error semantics before accepting a change. Compare a negative case, permissions of a shared tenant and adjacent periods where relevant. Reject unsafe reuse across different snapshots or scopes. A drop in query count alone proves no latency gain.

For example, to judge a change that resolves member ids once before a report read, time `MyApp.Reports.page/2` with and without that step **inside** the timed read, and check equality of the complete returned page. For a regression test, capture queries on a representative fixture. Pin the specific eliminated query or an invariant as the fixture grows, not wall-clock milliseconds or an incidental total across the whole app.

Report owner and call path, baseline, candidate, output comparison, trade-offs, residual noise and the cheapest next check. Distinguish development measurements from production observations. Link evidence from the run directory when available.
