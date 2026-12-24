# Elixir notes for operability-audit

Read the skill first. These commands find leads in an Elixir and Phoenix project; run them from the repository root.

## Find candidates

```sh
rg -n 'rescue|catch' lib -A4 | rg '_ ->|_error|:ok$|nil$'
rg -n '\{:error, _\w*\} ->\s*(:ok|nil|\[\]|%\{\})' lib
rg -n 'Logger\.(error|warning)\(' lib | rg -v '_id|inspect|#\{'
rg -n '\{:(cancel|discard), ' lib
rg -n ':telemetry\.execute|Telemetry\.' lib | head -80
rg --files | rg -i 'telemetry|runbook'
```

## Check each failure path

- Swallowed: look at `rescue`, `catch` and catch-all clauses. Let it crash, or return a kind and log once at the boundary.
- Signal: expected outcomes are `:info`, not errors.
- Silent job: a handler on Oban job telemetry reports exhausted retries.
- Repair: an admin action or a documented IEx snippet.
- Cost: use `telemetry-cost-audit` before adding a high-volume metric.
