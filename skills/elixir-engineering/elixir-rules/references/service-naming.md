# Name services for one domain action

If the project uses service modules, name each one for the action it performs
and keep one responsibility per service. Split independent creation, update,
deletion, and reassignment workflows. Do not create generic containers such as
`MutationService` or `ManagementService`, or dispatch unrelated actions through
an `operation` field. Reserve "mutation" terminology for the GraphQL boundary.

Why: single-action services stay reusable from GraphQL, LiveView, controllers,
jobs, and IEx.

```elixir
# Good
MyApp.Orders.OrderCancellationService.cancel(order, reason)
MyApp.Orders.OrderRefundService.refund(order, amount)

# Bad
MyApp.Orders.OrderManagementService.run(%{operation: :cancel, ...})
```

Keep transport schemas at the boundary. Use plain request and result structs
where they define a stable domain contract, and Ecto embedded schemas with
changesets when inputs need casting and validation. Share policy and
calculations through focused domain helpers. Pure persistence calls go directly
from the context to the repository; do not create pass-through services.
