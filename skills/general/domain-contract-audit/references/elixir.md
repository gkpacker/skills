# Elixir notes for domain-contract-audit

Read the skill first. These commands find leads in an Elixir and Phoenix project; run them from the repository root.

## Find starting points

```sh
rg -c '^\s*defdelegate ' lib                                             # broad delegation surfaces
rg -n 'def \w*(_in_transaction|lock_|upsert_|preload_)\w*' lib          # several collaboration levels
```

## Assess the operation

- An Elixir function can be public for internal module collaboration without belonging to the consumer-facing facade.
- A protocol used by another context still follows the facade and Boundary rules.
- Reuse Request schemas and Result structs that define a useful contract. Use Ecto casting and validation for typed input.
- Use `form-module-migration` (if installed) for transport Forms/Params and input coercion.
- Keep a direct facade-to-Repository read when it owns no business decision.
- Oban worker names and arguments are serialized contracts. Keep them distinct from internal Elixir APIs.
- Use `design-elixir-tests` (if installed) for the missing oracle.
