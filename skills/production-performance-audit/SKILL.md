---
name: production-performance-audit
description: Prioritize production performance work from logs and APM (Datadog or similar), then compare the same operations across deployed versions. Use for production latency, cumulative cost or post-release checks.
---

# Production Performance Audit

Read `AGENTS.md`, `CLAUDE.md` and the applicable rules. Default to a report. In an audit tree, ask the coordinator for measurements.

Use authorized read-only observability tools (Datadog, for example), filtered to the project's service and production environment. Do not deploy, change monitors, create schedules or export raw events. If access or a required measure is missing, name the gap. Local timings cannot fill a production comparison.

## Measure comparable populations

1. Record exact UTC boundaries, timezone, source, filters, duration units and sampling. Confirm the actual deployment with the version tags on logs and spans where present. Resolve commit identifiers and exclude rolling overlap. Compare equal windows with similar day, hour, traffic, job mix and error rates. A merge time alone cannot identify a release.
2. Select one observation per execution. Separate requests, GraphQL operations, worker executions and maintenance. Use a stable route template, reviewed operation name or worker class. Avoid mixing parent requests and child spans or treating sampled indexed spans as total traffic.
3. Per operation and version, obtain count, sum of durations, p95 on all observations and a separate count with duration strictly above one second using identical filters. Verify unit conversion before comparing. Paginate group results or disclose top-N truncation. Missing groups, percentile-only data and zero counts are different. Never sum percentiles, average p95s, or substitute p95 times count for cumulative time.
4. Rank cumulative duration, volume, slow count and p95 separately. Compare each operation's mean, p95, slow fraction and errors across versions. Check sample size and changes in volume before crediting a fix. Examine representative slow and ordinary traces of that operation. Separate SQL count, queue time, execution, decode, external calls and overlapping spans. Accumulated durations can exceed elapsed wall time.

## Rank normalized aggregates

Use [rank_operations.py](scripts/rank_operations.py) on **one source, version and window per file**. Map reviewed group names to opaque labels like `op1` in memory. Keep labels stable across release files and record only safe operation names in the report. Never include identifiers, queries, routes with parameters, logs, arguments or credentials. Input is a JSON array with one row per operation.

```json
[{"operation":"op1","count":120,"total_ms":35000,"over_1s":8,"p95_ms":1080}]
```

`<skill-dir>` is this skill's directory; keep the window file in a scratch directory outside version control.

```sh
python3 <skill-dir>/scripts/rank_operations.py < window.json
```

The tool rejects duplicate labels and unexpected fields. It cannot verify sampling or deployment identity. Run it separately on each window. Compare matching labels and flag newly seen or missing groups separately.

Report the matched windows and versions, observed ranks and deltas, sample caveats, affected code owner and smallest follow-up. Separate verified changes from hypotheses. Use [runtime-query-audit](../runtime-query-audit/SKILL.md) for local reproduction and [query-budget-audit](../query-budget-audit/SKILL.md) for a regression guard.
