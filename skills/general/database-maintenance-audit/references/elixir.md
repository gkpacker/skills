# Elixir notes for database-maintenance-audit

Compare production configuration in `config/runtime.exs` with the locked dependency. For Oban inspect `prune_jobs` in the configured engine. The Basic engine can prune completed rows by `scheduled_at`, while cancellation and discard use their own timestamps. Confirm the installed predicates, queue filter, cutoff and limit before evaluating an index.
