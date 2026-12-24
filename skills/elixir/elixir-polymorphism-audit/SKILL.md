---
name: elixir-polymorphism-audit
description: Review Elixir dispatch when adding a provider, a tool callback or type-specific behavior. Check protocol implementations, behaviours and guard boundaries.
---

# Elixir Polymorphism Audit

Read AGENTS.md, CLAUDE.md and the applicable rules. Report by default. Edit only on an implementation request or in audit-tree apply mode. Narrow these starting points to the selected scope.

```sh
rg -n 'defprotocol|defimpl|@derive|@behaviour|@optional_callbacks|function_exported\?' lib
rg -n 'defguard|case [\w.]*(type|kind|provider|source) do' lib
```

1. List the real alternatives, selector and owner. Use a protocol for an open operation selected by the first argument's type. Prefer deriving an existing protocol when its semantics fit. Check for unexpected Any fallbacks and verify the compiled implementation.
2. For a module selected by configuration or registry, compare its behaviour with every consumer probe. Inventory required and optional arities, generated functions, @impl context and callbacks supplied by libraries. Check a cold module before testing the warmed VM. Hand outcome differences to behavioral-contract-audit.
3. Keep closed business states and caller authorization in explicit clauses. Extract a guard only for identical facts about the same entity. An order and its customer account have independent lifecycles.
4. Compare one extension with the current implementation. Show the minimum files it would touch and a counterexample to the proposed dispatch.

Report the owner, caller, evidence, impact, smallest justified change and regression proof. Separate verified findings from candidates and name any checks left to CI.
