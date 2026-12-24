# Elixir notes for cross-surface-policy-audit

Read the skill first. These commands find leads in an Elixir and Phoenix project; run them from the repository root.

## Find the operation

```sh
# every spelling of the operation, for example:
rg -n 'delete_invoice|deleteInvoice' lib test
rg -n 'current_scope|current_user|claims|tenant_id|org_id' lib
```

Compare LiveView events with the GraphQL resolvers and the other channels.
