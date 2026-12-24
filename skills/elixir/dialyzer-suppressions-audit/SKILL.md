---
name: dialyzer-suppressions-audit
description: Audit Dialyzer warning filters, module-level suppressions and CI coverage in Elixir projects. Use for ignored warnings, opaque type violations and stale filters.
---

# Dialyzer Suppressions Audit

Read AGENTS.md, CLAUDE.md and the applicable rules. Report by default. Edit only on an implementation request or in audit-tree apply mode. Narrow these starting points to the selected scope.

```sh
rg -n '@dialyzer|ignore_warnings|list_unused_filters|call_without_opaque|dialyzer' lib test mix.exs .dialyzer_ignore.exs .github
git diff origin/main...HEAD -- .dialyzer_ignore.exs mix.exs .github
```

1. Inventory file filters, inline attributes, flags, application roots and generated modules. Match each suppression to the precise warning and library or application owner. Compare local and CI settings.
2. Verify warnings on the matching revision. A green check does not prove an ignored warning is absent. Look for unused filters and broad path regexes. Trace the raw failure and upstream generated code before changing an exception.
3. Fix application code or specs at the source. Only narrow an exception with direct warning evidence. Keep the diagnostic and line, verified scope and residual risk. Follow project rules for Dialyzer execution and defer unrequested full checks to CI.

Report the owner, caller, evidence, impact, smallest justified change and regression proof. Separate verified findings from candidates and name any checks left to CI.
