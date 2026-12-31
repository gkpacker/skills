# `| nil` names a nil that production produces

Each `| nil` asks every reader for a branch. When every field has one, Dialyzer
reports neither the missing value nor the dead branch. Write it only when you can
name the row, the input, or the state that is nil. An incomplete struct in a test
is not one.

Projects do not agree on `t()` for an Ecto schema: some mark every field `| nil`,
others type the saved row. If the project already chose, keep its convention. If
not, use this one.

| Type | When it allows nil |
|---|---|
| `t()` of a stored schema | It is a row read from the database: a field allows nil exactly when its column does. A `belongs_to` follows its foreign key, and `Ecto.Association.NotLoaded.t()` is a separate state. |
| A schema struct before its insert | Any field. Give it a second type, `built()`, in every function that the struct reaches: one inner `t()` cancels an outer `built()`. Never weaken `t()` for it. |
| `t()` of an embedded schema | It is the value that `apply_action/2` returns: no nil for a field that has a default or that the changeset requires in every mode. |
| `t()` of a plain struct | A required field is in `@enforce_keys`, and a collection defaults to `[]` or `%{}`. Only an optional answer allows nil. |

```elixir
schema "orders" do
  field :total_cents, :integer   # NOT NULL
  field :note, :string           # nullable
  belongs_to :buyer, Buyer       # buyer_id is NOT NULL
end

@type t :: %__MODULE__{
        id: integer(),
        total_cents: integer(),
        note: String.t() | nil,
        buyer_id: integer(),
        buyer: Buyer.t() | Ecto.Association.NotLoaded.t()
      }

# Before the insert, any field can be nil.
@type built :: %__MODULE__{}

@spec changeset(built(), map()) :: Ecto.Changeset.t(built())
```

- Fields that are nil together, or nil for one status, are separate states: write
  one struct or tagged tuple per state.
- An argument allows nil only when a caller sends it. Decide at the edge, then
  pass the value.
- A function that reads some keys of any map takes a map type with those keys,
  not `t()`.
- A function returns nil only when "none" is a normal answer (`get_*`). Otherwise
  write `fetch_*` with `{:ok, value} | {:error, reason}`.
- Write `| nil` at the field or the argument, not inside a named type, so that the
  reader sees it.
- A nullable column that never holds nil needs a `NOT NULL`
  ([migration safety](migration-safety.md)), not only a type that denies it.
- A column that only its database default fills is nil in the struct that
  `Repo.insert/2` returns. Set the default in the schema too.
- When Dialyzer reports a dead nil branch, find out if an unsaved struct reaches
  it: then a spec needs `built()`. Otherwise delete the branch
  ([reachable states](reachable-states.md)). Do not widen `t()`.
- The compiler does not compare a value with its typespec. Run Dialyzer before you
  push a type that became narrower.

To review the types that exist, use `nil-contract-audit` when it is installed.
