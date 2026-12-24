# Elixir notes for data-lifecycle-audit

Read the skill first. These commands find leads in an Elixir and Phoenix project; run them from the repository root.

## Find the entry points and their tests

```sh
rg -n 'delete_(user|account)|erase|anonymi[sz]|purge|reset_|retention|deleted_at' lib
rg -ln 'delete|erase|anonymi|reset|retention' test
```

The schema dump is usually `priv/repo/structure.sql`. Compare it with the migrations and the Ecto schemas.
Use `design-elixir-tests` (if installed) for proof design.
