# Elixir notes for external-call-resilience-audit

Read the skill first. These commands find leads in an Elixir and Phoenix project; run them from the repository root.

## Inventory the calls

```sh
rg -l 'Req\.(new|get|post|put|patch|delete|request)|Finch\.|Tesla|HTTPoison' lib
rg -n 'receive_timeout|connect_options|pool_timeout|retry:|max_retries' lib config
rg -n '@callback' lib -g '*behaviour*' -g '*client*'
rg -n 'max_attempts|unique:|backoff' lib
rg -n -i 'webhook' lib
```

A LiveView task is a caller too: give the call an explicit limit shorter than the task's own.

## Check each call

- Retry: Req retries by default for some requests. Check that Req and the Oban job do not multiply.
- Error shape: translate to a kind (`:rate_limited`, `:unavailable`, `:rejected`) in the adapter, and match the catch-all `{:error, reason}`.
- Rate limit: snooze the Oban job on a 429.
- Prove with `Req.Test` or the port's mock.
