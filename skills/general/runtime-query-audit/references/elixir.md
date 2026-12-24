# Elixir notes for runtime-query-audit

Review [query_probe.exs](../scripts/query_probe.exs) before loading it in the verified local session (Tidewave when the project has it, otherwise IEx). `<skill-dir>` is this skill's directory. The probe takes the Repo query event (by default `[:my_app, :repo, :query]` for `MyApp.Repo`; check the Repo's `:telemetry_prefix`) and a zero-argument read. Use seeded fixtures and stop if one is missing.

```elixir
{probe, _} = Code.eval_file("<skill-dir>/scripts/query_probe.exs")
user = MyApp.Repo.get_by!(MyApp.Accounts.User, email: "seed@example.com")
{_result, stats} = probe.([:my_app, :repo, :query], fn -> MyApp.Reports.dashboard(user, today: ~D[2030-01-15]) end)
stats
```

- Return only stats. Use `total_queries` for the operation. Report `queries` (calling process) and `task_queries` (descendants linked by `$callers`) separately. Await tasks before returning. Detached processes and unrelated callers are outside the measurement. Only caller events contribute SQL, bind comparisons and per-query timings. `extra_reads` counts exact repeats after the first by source. Timings include sample counts and microseconds. Use [preload-audit](../../preload-audit/SKILL.md) for association choices.

Run the probe tests with `elixir -pa _build/test/lib/telemetry/ebin <skill-dir>/scripts/test_query_probe.exs` from the repository root after test dependencies are built.
