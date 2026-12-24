# A per-row aggregate lookup is a lateral subquery, not a derived table

Postgres does not push a join predicate into a `GROUP BY` derived table. A
`LEFT JOIN (SELECT account_id, max(inserted_at) FROM orders GROUP BY account_id)`
aggregates the whole child table on every call, even when the outer query
touches ten accounts.

## Rule

Correlate the lookup on the outer row and join it with `:left_lateral` and
`on: true`:

```elixir
latest_order =
  from(o in Order,
    where: o.account_id == parent_as(:account).id,
    select: %{latest_at: max(o.inserted_at)}
  )

join(query, :left_lateral, [account: _a], lo in subquery(latest_order),
  on: true,
  as: :latest_order
)
```

An aggregate without `GROUP BY` always returns one row, so `ON TRUE` keeps
outer rows with no match. The planner probes the child's index once per outer
row. Make sure the correlated column (`orders.account_id` here) is indexed.

Keep the derived table only when the outer query needs most of the child
table, such as a coordinator that scans every account.
