# Elixir notes for authorization-scope-audit

Read the skill first. These commands find leads in an Elixir and Phoenix project; run them from the repository root.

## Collect candidates

```sh
rg -n 'pipe_through|live |get "|post "|forward ' lib/*_web/router.ex
rg -n 'handle_event\(|resolve |middleware|use Oban\.(Pro\.)?Worker' lib
rg -n 'Repo\.(get|get!|get_by|one|all|update_all|delete_all)|current_scope|current_user|authorize|_id: ' lib
rg -n 'defmodule .*(Scope|Policy|Authorization|Permission)' lib
```

Inspect LiveView scope after a tenant switch and LiveComponent props. Trace event execution even when a button is hidden or a view is read-only.

## Find guard tests

```sh
rg -ln 'authoriz|permission|tenant|scope' test
```

Use `design-elixir-tests` for proof design, and `entry-point-orchestration` or `repository-query-migration` for ownership changes, when installed.
