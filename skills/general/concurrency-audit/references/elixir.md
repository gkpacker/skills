# Elixir notes for concurrency-audit

Read the skill first. These commands find leads in an Elixir and Phoenix project; run them from the repository root.

## Find candidates

```sh
rg -n 'Repo\.(get|get_by|one|exists\?|aggregate)' lib -A12 | rg 'Repo\.(insert|update|delete)'
rg -n 'if .*(count|exists\?|length|nil)' lib -A6 | rg 'Repo\.insert|create_'
rg -n 'get_or_create|find_or_create|ensure_' lib
rg -n 'lock\("FOR UPDATE|on_conflict|optimistic_lock|update_all' lib
rg -n 'unique: \[|unique_constraint' lib
```

Also read every struct that a LiveView loads at mount and writes later: the row can change between the two.

## Repairs in Ecto and Oban

| Race | Repair |
|---|---|
| Check then act | A unique index with `on_conflict`, or `update_all` with the condition |
| Lost update | Two writers each write a full changeset: write only the changed fields, or lock the row in the transaction that decides |
| Stale struct | A changeset built from a struct loaded earlier: load the stored row inside the writer |
| Duplicate work | An Oban unique key, or a claim with a conditional update that one actor wins |

Do not serialize through a GenServer what one statement can decide. Read the project's Elixir pitfalls rules, when it has them.
