# Elixir notes for query-plan-audit

For a reviewed local read with bound parameters use `MyApp.Repo.query!("EXPLAIN (ANALYZE, BUFFERS, FORMAT JSON, TIMING OFF) " <> sql, params, log: false)`. Apply the safety checks in the skill first.
