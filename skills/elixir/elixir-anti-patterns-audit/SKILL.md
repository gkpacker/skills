---
name: elixir-anti-patterns-audit
description: "Review Elixir code against the official anti-pattern guides for code, design and processes. Use for Elixir-specific maintainability reviews across modules."
---

# Elixir Anti-patterns Audit

Read AGENTS.md, CLAUDE.md and the applicable project rules. Report by default. Edit only on an implementation request or in audit-tree apply mode.

Narrow this search to the requested area.

```sh
rg -n '\b(raise|rescue|catch|throw)\b|Map\.get\(|\w+\[:\w+\]' lib
```

1. Check the pinned Elixir version and the applicable [official guide](https://hexdocs.pm/elixir/what-anti-patterns.html). Select a real caller and identify the documented pattern by name. Compare the guide's assumptions with the project’s idioms and supported versions.
2. Inspect examples such as using exceptions for expected control flow, dynamic access to required map fields or passing large records when the caller only needs one fact. Trace the extra failure mode, hidden contract or coupling. Optional keys and shared domain values may be intentional.
3. Compare the documented refactoring on valid, missing and unexpected inputs. Preserve public error shapes, protocol dispatch and execution order. A syntactic match or linter warning alone is insufficient.

Report the pattern, guide section, file and caller, observed consequence, exception considered and minimal regression case. Route complex `with` failures to `with-clause-audit` and unnecessary process boundaries to `genserver-necessity-audit` without duplicating findings.
