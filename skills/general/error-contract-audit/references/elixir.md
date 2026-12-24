# Elixir notes for error-contract-audit

```sh
rg -n 'Repo\.(transaction|transact)|Repo\.rollback|Ecto\.Multi|rescue|:error,' lib
rg -n '@spec .*:error|action_fallback|put_flash\(\w+, :error' lib
```

Check `with` fallthrough and overly broad unions like `atom() | term()`. See `typespec-coverage-audit` for missing specs if installed.
