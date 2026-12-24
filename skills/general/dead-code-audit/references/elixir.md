# Elixir notes for dead-code-audit

From the repository root (`<skill-dir>` is this skill's directory), pass the
modules in scope. Use a current local test build. The script reads BEAM files
without loading application code.

```sh
elixir <skill-dir>/scripts/candidates.exs MyApp.Orders MyApp.Billing
```

The output lists exports without a direct import from another compiled module
in the application's ebin directory, `_build/test/lib/<app>/ebin` with `<app>`
read from `mix.exs`. Set AUDIT_EBIN for a different build location or an
umbrella app; callers in other apps are not counted. Confirm the checkout and freshness of callers as well as targets.
If artifacts are missing or stale, use source searches and report the gap.
Follow project rules for any compile or unused-code checks.
