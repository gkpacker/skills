---
name: metaprogramming-audit
description: Review Elixir macros, use, generated callbacks, guards and external resources. Use for repeated declarations or hidden compilation work.
---

# Metaprogramming Audit

Read AGENTS.md, CLAUDE.md and the applicable rules. Report by default. Edit only on an implementation request or in audit-tree apply mode. Narrow these starting points to the selected scope.

```sh
rg -n 'defmacro|defguard|@before_compile|@external_resource|quote do' lib
rg -n '__using__|File\.(read|ls|stream)!?\b.*__DIR__|Code\.eval' lib
```

1. Compare the repeated syntax with a function, a behaviour and a guard. Require a compile-time reason such as module attributes, injected definitions or guard syntax. Keep runtime policy and effects explicit in the caller.
2. Inspect emitted names, hygiene, evaluation count, defaults, arities and source locations. Validate literal options before accessing files. Check paths are portable and tracked with @external_resource. Never expand untrusted code.
3. Compare generated exports and resource contents for all consumers. Exercise invalid declarations, a representative golden fixture and a changed input. Hand compile fan-out to compile-dependency-audit. Report which details must remain visible locally.

Report the owner, caller, evidence, impact, smallest justified change and regression proof. Separate verified findings from candidates and name any checks left to CI.
