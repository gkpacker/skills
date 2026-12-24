# Let unexpected failures crash

Do not `rescue` an exception to return `nil`, `:not_found`, `0`, or a user-facing string.

Why: a rescue that converts a bug into a normal-looking value hides the bug and lets bad state flow downstream.

Cast expected invalid input with `Ecto.UUID.cast/1` (or the matching parser) before the query. If the domain already returns `nil` or `{:error, :not_found}`, do not wrap the call in `try`. Unexpected errors belong at the process boundary (Oban, the Phoenix endpoint, a supervised task).

```elixir
# Bad
def get_order(id) do
  Repo.get(Order, id)
rescue
  Ecto.Query.CastError -> nil
end

# Good
def get_order(id) do
  case Ecto.UUID.cast(id) do
    {:ok, uuid} -> Repo.get(Order, uuid)
    :error -> nil
  end
end
```
