# Elixir notes for multi-owner-read-audit

Read the skill first. These commands find leads in an Elixir and Phoenix project; run them from the repository root.

## List the operations

```sh
rg -n 'def (registry|sources|providers|sections|steps)\b' lib
rg -n 'Enum\.(map|flat_map|reduce)\(@?(sources|providers|modules|sections|steps)\b' lib
rg -l 'defmodule .*(Overview|Summary|Recap|Dashboard|Report)' lib
```

## Measure one operation

Without a query-capture test helper, use the query probe of `runtime-query-audit`; it also finds the caller of a repeat.
Follow `query-plan-audit` for a constant count that hides growing work.
Do not hide repeats with a process dictionary.
