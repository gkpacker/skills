---
name: pattern-matching-audit
description: "Review Elixir pattern matching, guards and clause selection. Use when nested conditionals, repeated field reads or overlapping clauses obscure accepted input shapes."
---

# Pattern Matching Audit

Read AGENTS.md, CLAUDE.md and the applicable project rules. Report by default. Edit only on an implementation request or in audit-tree apply mode.

Narrow this search to the requested area.

```sh
rg -n '\b(case|cond|when)\b|Map\.(get|fetch|has_key\?)\(' lib
```

1. Trace one producer through function heads, `case`, `cond` and guards. List reachable tuples, maps, structs, empty collections and exceptions. Note clause order, pinned values and variables that would otherwise rebind.
2. Compare a structural match with repeated checks. Remember that `%{}` matches any map, including structs, while a key pattern requires presence. Distinguish missing keys from explicit `nil` and string keys from atom keys. A failing guard can fall through to a later clause.
3. Check strict matching versus loose numeric comparison, truthiness and evaluation order before rewriting. Preserve intentional catchalls at external boundaries and explicit error tuples. Prefer a conditional for unrelated predicates where matching adds no information.

Report the source clauses, smallest differentiating input, expected branch and equivalent or corrected match. Test both a specific clause and its nearest fallback. Route compiler diagnostics to `compiler-inference-audit`.
