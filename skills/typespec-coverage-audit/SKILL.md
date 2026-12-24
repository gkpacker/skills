---
name: typespec-coverage-audit
description: Measure Elixir @spec coverage. Use to review new public APIs and arity changes, missing typespecs and lost contracts against a Git base.
---

# Typespec Coverage Audit

Read AGENTS.md, CLAUDE.md and the applicable rules. Report by default. Edit only on an implementation request or in audit-tree apply mode. Narrow these starting points to the selected scope.

Run from the repository root; `<skill-dir>` is this skill's directory. Paths default to `lib`.

```sh
elixir <skill-dir>/scripts/typespec_audit.exs --report lib/my_app/billing
elixir <skill-dir>/scripts/typespec_audit.exs --base "$(git merge-base HEAD origin/main)" lib
elixir <skill-dir>/scripts/test_typespec_audit.exs
```

1. Compare direct public def declarations by module, function and declared arity. Repeated clauses and defaults count once. Exclude delegates, private helpers, generated declarations and callbacks with explicit @impl. Inspect dynamically generated APIs separately.
2. Use --report for a complete source inventory. Use --base for new gaps in the chosen paths; it exits 1 when it finds one. Check both moved and deleted files. A moved operation may be newly exposed under a different module. Report that distinction.
3. Trace accepted inputs and actual returns through every clause before writing a spec. Preserve the actor and tenant types, optional arities, nil cases and errors. Do not use term() just to satisfy the check. Before using it as a gate, verify that it fails for a new gap and accepts an unchanged legacy gap.

Report the owner, caller, evidence, impact, smallest justified change and regression proof. Separate verified findings from candidates and name any checks left to CI.
