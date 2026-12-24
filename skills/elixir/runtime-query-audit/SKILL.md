---
name: runtime-query-audit
description: Trace Ecto query counts, N+1 behavior and duplicate reads in one operation. Use to measure an existing repeated-read hypothesis.
---

# Runtime Query Audit

Read AGENTS.md, CLAUDE.md and the applicable rules. Follow the [measurement protocol](../runtime-regression-audit/SKILL.md). Default to a report. Edit only with implementation authority.

Review [query_probe.exs](scripts/query_probe.exs) before loading it in the verified local session (Tidewave when the project has it, otherwise IEx). `<skill-dir>` is this skill's directory. The probe takes the Repo query event (by default `[:my_app, :repo, :query]` for `MyApp.Repo`; check the Repo's `:telemetry_prefix`) and a zero-argument read. Use seeded fixtures and stop if one is missing.

```elixir
{probe, _} = Code.eval_file("<skill-dir>/scripts/query_probe.exs")
user = MyApp.Repo.get_by!(MyApp.Accounts.User, email: "seed@example.com")
{_result, stats} = probe.([:my_app, :repo, :query], fn -> MyApp.Reports.dashboard(user, today: ~D[2030-01-15]) end)
stats
```

- Return only stats. Use `total_queries` for the operation. Report `queries` (calling process) and `task_queries` (descendants linked by `$callers`) separately. Await tasks before returning. Detached processes and unrelated callers are outside the measurement. Only caller events contribute SQL, bind comparisons and per-query timings. `extra_reads` counts exact repeats after the first by source. Timings include sample counts and microseconds. Use [preload-audit](../preload-audit/SKILL.md) for association choices.
- Verify listener removal after success or failure. Keep operations bounded. Reject a run with missing expected events. Instrumentation adds cost. Compare a clean timing pass.
- Trace repeat groups back to callers. Compare increasing list lengths for N+1. Check reads separated by writes, varying permissions and intentionally different preloads. Share matching inputs within the request first.

Run the probe tests with `elixir -pa _build/test/lib/telemetry/ebin <skill-dir>/scripts/test_query_probe.exs` from the repository root after test dependencies are built.
