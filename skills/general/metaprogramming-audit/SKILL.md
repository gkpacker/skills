---
name: metaprogramming-audit
description: Review macros, decorators, generated APIs and build-time resources. Use for repeated declarations, implicit effects or hidden compilation work.
---

# Metaprogramming Audit

Read AGENTS.md, CLAUDE.md and the applicable rules. Report by default. Edit only on an implementation request or in audit-tree apply mode. Narrow these starting points to the selected scope.

Locate code generators, macro definitions, decorators, registration hooks, templates and resource reads. Identify when each executes. See the [Elixir notes](references/elixir.md) for project searches.

1. Compare the repeated syntax with a function, an interface and an explicit registration. Identify what requires generation, such as declarations checked by the compiler. Keep runtime policy and effects explicit in the caller.
2. Inspect emitted names, hygiene, evaluation count, defaults, arities and source locations. Validate literal options before accessing files. Check paths are portable and tracked by the build system. Never expand untrusted code.
3. Compare generated exports and resource contents for all consumers. Exercise invalid declarations, a representative golden fixture and a changed input. Hand compile fan-out to compile-dependency-audit. Report which details must remain visible locally.

Report the owner, caller, evidence, impact, smallest justified change and regression proof. Separate verified findings from candidates and name any checks left to CI.
