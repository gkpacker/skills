# Elixir notes for post-commit-effects-audit

```sh
rg -n 'Repo\.transact|Multi\.run|Repo\.transaction' lib -A25 | rg 'broadcast|invalidate|Cache\.|Mailer|deliver|Analytics\.|Req\.|Oban\.insert\(|PubSub'
rg -n 'def \w+\(.*\) do' lib -A12 | rg -B1 'broadcast|invalidate' | rg 'Repo\.(insert|update|delete)'
rg -n 'Oban\.insert!?\(' lib | rg -v 'Multi|transact'
```

Follow nested `Repo.transact` calls to the outermost `{:ok, _}`. Check whether the Oban insert uses the same transaction and Repo.
