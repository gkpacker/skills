# Elixir notes for idempotency-audit

Read the skill first. These commands find leads in an Elixir and Phoenix project; run them from the repository root.

## Inventory writes

```sh
rg -n 'field :(create_|add_|apply_|toggle_|publish_|send_|import_)|def handle_event\(|def perform\(|post "' lib
rg -n 'Repo\.(insert|update|delete)|Multi\.(insert|update)|inc:|Oban\.insert' lib
rg -n -i 'idempoten|replay|on_conflict|unique_index|duplicate|twice' lib priv/repo/migrations test
```

## Follow the identity

- Check GraphQL inputs and resolver mapping separately from LiveView form state.
- For Oban jobs, distinguish enqueue uniqueness from retrying `perform/1`.
- Under the Ecto SQL sandbox, concurrent tasks can share one connection, which cannot show a real race.
