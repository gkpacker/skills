# Entrypoints only translate; domain services assemble

A REST controller, LiveView, GraphQL resolver, AI or MCP tool, and Oban worker
parses its input, calls one facade or service operation, and translates the
result. It does not compose several domain calls, choose statuses, filter
windows, or derive figures. That assembly lives in a domain read or command
service that every surface calls.

Why: each surface that assembles its own copy of an answer drifts when the
business rule changes, and the surfaces then disagree.

When a change touches an entrypoint that assembles domain data:

1. Inventory the other surfaces that build the same answer.
2. Add parity tests that lock the current answers.
3. Extract the service and move each touched surface onto it.

A new surface (such as a new `/v1` endpoint) never adds another copy of an
assembly that a tool or resolver already does. When installed, use
`entry-point-orchestration` for the move.

A cross-surface parity test is scaffolding for the move: it locks the old
answers while the surfaces still compute on their own. After every surface
calls the service, delete it. The service test owns the numbers and each
boundary test owns its translation, so a test that compares two callers of
one service proves nothing new. Keep a drift test only for a surface that
still computes on its own path, in that surface's test file.

Display-currency conversion, localized copy, and the transport shape stay at
the boundary; the service returns native `Decimal`, `Date`, and domain
structs.

```elixir
# Bad: the controller assembles the overview
def show(conn, _) do
  accounts = Accounts.list(scope)
  bills = Bills.upcoming(scope, Date.utc_today())
  json(conn, %{total: sum(accounts), due: filter_due(bills)})
end

# Good: one service answers; the controller translates
def show(conn, _) do
  with {:ok, overview} <- MyApp.Finance.FinancialOverview.fetch(scope, today: today) do
    json(conn, OverviewJSON.render(overview))
  end
end
```
