---
name: compiler-inference-audit
description: Review compiler and type checker inference and unreachable branches. Use for incompatible shapes, guard narrowing and redundant clauses after changing data contracts.
---

# Compiler Inference Audit

Read AGENTS.md, CLAUDE.md and the applicable rules. Report by default. Edit only on an implementation request or in audit-tree apply mode. Narrow these starting points to the selected scope.

Identify the pinned toolchain, strictness settings and affected build targets. Start with recorded diagnostics for those files. See the [Elixir notes](references/elixir.md) for project searches.

1. Confirm the diagnostic comes from a build that checked the affected modules. Separate inferred types, declared types and runtime validation.
2. Trace values through pattern matches, guards, conversions, control flow and callers. Compare the producer with each reachable clause and the documented contract. A dynamic input can still fail even when the compiler is silent.
3. Prefer precise signatures and normalized inputs over redundant catchalls. Reproduce the affected caller and add regression proof before deleting a branch. Verify warnings as errors and the intended outcome. Avoid suppressions and macros that hide the offending call.

Report the owner, caller, evidence, impact, smallest justified change and regression proof. Separate verified findings from candidates and name any checks left to CI.
