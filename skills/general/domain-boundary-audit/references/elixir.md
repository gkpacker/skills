# Elixir notes for domain-boundary-audit

Read the skill first. These commands find leads in an Elixir and Phoenix project; run them from the repository root.

## Rank the contexts

Rank the top-level modules under `lib/<app>` by public definitions and `defdelegate` count:

```sh
rg -c '^\s*def(delegate)? ' lib -g '*.ex'
```

A Phoenix context and an Elixir namespace are not proof of a bounded context.

## Find the executable boundaries

Look for architecture tests, Boundary declarations, Credo checks and their exception lists:

```sh
rg -n 'use Boundary|dirty_xrefs|boundary|architecture' mix.exs lib test
```

Never widen Boundary `exports` or `dirty_xrefs` merely to accommodate existing violations.
Repositories stay private to their context when the project follows that rule.
