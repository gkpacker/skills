---
name: compiler-inference-audit
description: Review Elixir compiler inference and unreachable branches. Use for incompatible shapes, guard narrowing and redundant clauses after changing data contracts.
---

# Compiler Inference Audit

Read AGENTS.md, CLAUDE.md and the applicable rules. Report by default. Edit only on an implementation request or in audit-tree apply mode. Narrow these starting points to the selected scope.

```sh
rg -n 'warnings[-_]as[-_]errors|elixir' .tool-versions mix.exs .github
rg -n 'defp? .*when |struct!|%[A-Z][a-zA-Z.]+\{' lib   # narrow to the changed modules
```

1. Confirm the pinned Elixir version and capture compiler diagnostics from a build that actually compiled the affected modules. Distinguish compiler inference, Dialyzer typespec results and runtime input validation.
2. Trace values through pattern matches, guards, structs, with expressions and callers. Compare the producer with each reachable clause and the documented contract. A dynamic input can still fail even when the compiler is silent.
3. Prefer precise heads and normalized inputs over redundant catchalls. Reproduce the affected caller and add regression proof before deleting a branch. Verify warnings as errors and the intended outcome. Avoid suppressions and macros that hide the offending call.

Report the owner, caller, evidence, impact, smallest justified change and regression proof. Separate verified findings from candidates and name any checks left to CI.
