---
name: with-clause-audit
description: "Audit Elixir with chains for failure provenance, ambiguous else clauses, unhandled values and ignored side effects. Use when multi-step workflows return misleading errors."
---

# With Clause Audit

Read AGENTS.md, CLAUDE.md and the applicable project rules. Report by default. Edit only on an implementation request or in audit-tree apply mode.

Narrow this search to the requested area.

```sh
rg -n '\bwith\b|<-|^\s*else\b' lib
```

1. List each generator, plain match and expression in execution order. Record success pattern, unmatched values, raised exceptions, possible writes and which later steps must be skipped after failure.
2. Trace unmatched `<-` results into `else` or the caller. A failed `=` match raises instead. Check for uncovered values that raise `WithClauseError`, and variables bound inside the chain that are unavailable to `else`.
3. Compare two steps that can return the same error, such as `{:error, :not_found}`. Determine whether the caller needs different outcomes. Normalize at the producing helper or tag the step only when that distinction matters.
4. Verify the result of every effectful step and the surrounding transaction's rollback behavior. A short-circuited chain cannot undo earlier writes by itself.

Report generator and caller locations, a failure table, ambiguous outcomes and a regression case proving both the returned error and absence of later effects.
