---
name: runtime-query-audit
description: Trace SQL query counts, N+1 behavior and duplicate reads in one operation. Use to measure an existing repeated-read hypothesis.
---

# Runtime Query Audit

Read AGENTS.md, CLAUDE.md and the applicable rules. Follow the [measurement protocol](../runtime-regression-audit/SKILL.md). Default to a report. Edit only with implementation authority.

Use the driver, ORM or request tracing hooks to count executed statements for one bounded operation. For the bundled Ecto probe see the [Elixir notes](references/elixir.md).

- Start after fixture setup. Tag the request or connection, count awaited child tasks separately and exclude unrelated requests. Record any detached work outside the capture window.
- Group by call site and statement shape. Distinguish identical reads from the same shape with different bindings. Compare bindings locally and return only aggregate counts and durations with units. Never export statements or parameter values. Use [preload-audit](../preload-audit/SKILL.md) for association choices.
- Verify listener removal after success or failure. Keep operations bounded. Reject a run with missing expected events. Instrumentation adds cost. Compare a clean timing pass.
- Trace repeat groups back to callers. Compare increasing list lengths for N+1. Check reads separated by writes, varying permissions and intentionally different preloads. Share matching inputs within the request first.
