# Concurrent writes and effects after the commit

Transaction boundaries, provider calls, and Oban inserts are covered by
[atomic service writes](atomic-service-writes.md). This rule covers what
happens beside them.

## Two actors can write at once

Assume two tabs, a double click, a webhook with a sync job, and two retries.

- Replace a read followed by an insert with a unique index and `on_conflict`, or
  with `unique_constraint/3` and a handled error.
- Replace a counter or limit check with one conditional `update_all` and match
  on the affected row count.
- Load the stored row in the writer. A struct loaded at mount can be stale, and
  a change back to its old value is an empty changeset that writes nothing.
- Cast only the fields the action changes, so two writers do not undo each other.
- Prefer a constraint to a lock, and a lock to a process. Lock rows in one order.
- Oban `unique` prevents a duplicate job, not a duplicate effect. Keep
  `perform/1` idempotent.

```elixir
# Bad: two requests both read 9
if count_invites(team) < 10, do: create_invite(team)

# Good: one statement decides
from(t in Team, where: t.id == ^id and t.invite_count < 10)
|> Repo.update_all(inc: [invite_count: 1])
|> case do
  {1, _} -> :ok
  {0, _} -> {:error, :limit_reached}
end
```

## Effects run after the commit

A PubSub broadcast, cache invalidation, email, or analytics event inside the
transaction can be seen before the row is visible, and it survives a rollback.

- Return the facts from the transaction. Run the effect after `{:ok, _}`.
- The outermost transaction owner runs the effects. A function that can be called
  inside another transaction returns them as data.
- If the effect must not be lost, insert an Oban job in the same transaction.
- Test it from the observer: subscribe, or read through the cache, and assert the
  committed value.
