# No `case` Inside a `case`

Never nest a `case`, `cond`, or `if` directly inside another `case` branch, and never open a `with` inside a `case` branch. Hoist sequential success conditions into one `with`. Normalize failures in the step that owns them when different steps have different error meanings.

Why: nested branching reads as a staircase and hides which failure belongs to which step.

```elixir
# Bad: two constructs, one staircase
case Orders.get_open(user.id, order_id) do
  nil -> {:error, :order_not_found}
  %Order{} = order ->
    with {:ok, cancelled} <- order |> Order.cancel_changeset() |> Repo.update() do
      {:ok, cancelled}
    end
end

# Good
with %Order{} = order <- Orders.get_open(user.id, order_id),
     {:ok, cancelled} <- order |> Order.cancel_changeset() |> Repo.update() do
  {:ok, cancelled}
else
  nil -> {:error, :order_not_found}
  {:error, reason} -> {:error, reason}
end
```

A nil-returning lookup is a good `with` clause: match the struct on the left and catch `nil` in `else`. Use `case` only when the lookup's failure is the function's only branch and nothing follows it.

How to refactor: the "must succeed to proceed" steps become `with` clauses. Let normalized `{:error, reason}` tuples propagate without a redundant `else`. Keep `else` only when its patterns have one clear meaning across the failed steps; do not wait for a clause-count threshold to separate unrelated failures. Do not use `with` for a single step. When a branch needs its own non-trivial error wrapping, extract a private function per branch.
