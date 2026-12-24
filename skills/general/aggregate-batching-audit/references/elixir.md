# Elixir notes for aggregate-batching-audit

Read the skill first. These commands find leads in an Elixir and Phoenix project; run them from the repository root.

```sh
rg -n 'Repo\.aggregate|sum\(|group_by|Date\.range|Enum\.map.*(month|period|week)' lib
```

- Follow `composable-queries` when installed.
- Preserve `Decimal` precision.
- Use `query-budget-audit` to show how reads grow with periods.
