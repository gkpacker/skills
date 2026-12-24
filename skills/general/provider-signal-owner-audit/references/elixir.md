# Elixir notes for provider-signal-owner-audit

Read the skill first. These commands find leads in an Elixir and Phoenix project; run them from the repository root.

## Find copies

```sh
rg -il 'webhook|Req\.|Finch|Tesla|HTTPoison' lib
rg -n '~r[/"(\[|]' lib
rg -n '\w+\["\w+"\]|Map\.get\(\w+, "\w+"|%\{"(status|type|event|code|category|metadata)" =>' lib
rg -n '\w*(status|type|event|code|category)\w*\s+(in|not in)\s+(\[|~w|@)' lib
rg -n '"[a-z_]+\.[a-z_.]+"' lib -g '*.ex'
rg -n '(\["\w+"\]|\.\w+) \|\| |coalesce\(' lib
```

## Migrate one signal

Run Dialyzer when specs change.
