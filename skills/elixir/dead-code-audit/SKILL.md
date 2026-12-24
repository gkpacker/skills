---
name: dead-code-audit
description: Audit Elixir code for unused exports, obsolete delegates, test-only APIs and unreachable helpers. Use for dead code or visibility reviews. Distinguish indirect runtime contracts from genuine removal candidates.
---

# Audit unused code

Read AGENTS.md, CLAUDE.md and the applicable domain and test rules. Report
findings by default. Edit only under an implementation request or audit-tree
apply mode.

## Collect evidence

From the repository root (`<skill-dir>` is this skill's directory), pass the
modules in scope. Use a current local test build. The script reads BEAM files
without loading application code.

```sh
elixir <skill-dir>/scripts/candidates.exs MyApp.Orders MyApp.Billing
```

The output lists exports without a direct import from another compiled module
in the application's ebin directory, `_build/test/lib/<app>/ebin` with `<app>`
read from `mix.exs`. Set AUDIT_EBIN for a different build location or an
umbrella app; callers in other apps are not counted. Confirm the checkout and freshness of callers as well as targets.
If artifacts are missing or stale, use source searches and report the gap.
Follow project rules for any compile or unused-code checks.

For each candidate, search the exact symbol including captures, atoms,
delegates and aliases with `git grep -n -F 'function_name'`. Inspect the
head, defaults, guards, pipelines and arity. Trace wrappers to the last
live target. Review compiler warnings for private helpers. Check history
with `git log -S'function_name' -- path` to find the displaced consumer.

## Classify before removing

- Local callers only may justify private visibility. Test callers only may
  protect a real contract. Keep the assertion against the live operation.
- Check behaviour callbacks, macros, dynamic apply, routes, GraphQL, tool
  registries, Oban jobs including queued names, configuration, scripts,
  release tasks, operational docs and external clients. Record any unresolved
  dispatch or compatibility constraint. Keep those operations.
- For each proposed removal give the file, line, module, name, arity,
  evidence, scope searched, replacement and verification plan. Separate
  uncertain candidates and intentional public APIs from safe removals.

When applying, protect the surviving behavior and authorization first,
remove the smallest unused chain, check public schemas and rerun the
applicable architecture and focused checks. Never infer production inactivity
from a compiled import count.
