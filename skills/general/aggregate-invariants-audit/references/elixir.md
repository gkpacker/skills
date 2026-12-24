# Elixir notes for aggregate-invariants-audit

Read the skill first. These commands find leads in an Elixir and Phoenix project; run them from the repository root.

## Find the transaction owners

```sh
rg -n 'Repo\.transaction|Repo\.transact|Ecto\.Multi' lib
```

- An Ecto association or schema does not define an aggregate. Do not prescribe one aggregate per Ecto schema.
- Include changesets when you trace mutators. A nested changeset can change another aggregate through an association.
- Follow a lock into the repository module before you claim a race or a deadlock.
- Use `design-elixir-tests` (if installed) for proof design.
