---
name: compile-dependency-audit
description: Review Elixir compile-time dependencies and recompilation. Use for xref graphs, macro changes, export edges, cycles and module attributes.
---

# Compile Dependencies Audit

Read AGENTS.md, CLAUDE.md and the applicable rules. Report by default. Edit only on an implementation request or in audit-tree apply mode. Narrow these starting points to the selected scope.

```sh
mkdir -p .context/tmp
mix xref graph --format stats
mix xref graph --format cycles --label compile-connected
mix xref graph --format plain > .context/tmp/xref-candidate.txt
mix xref graph --sink lib/my_app/schema.ex --label compile --only-direct
```

1. Use a current compiled test build (`MIX_ENV=test`, or the project's wrapper) and a comparable baseline from CI or a prior build. Record both revisions and toolchain differences. Reuse a coordinator's graph when available. Never run concurrent builds in a shared tree.
2. Compare the graphs by source, target and label. Separate runtime, export and compile edges. Check cycle membership, compile-connected counts and direct consumers. Identify the exact use, require, attribute or generated code behind each increase (`mix xref trace <file>` helps).
3. Prefer a small stable leaf for a shared guard. Check if runtime data can move out of a module attribute without losing build validation. Confirm external resources stay tracked. Report edge deltas separately from measured build time and leave recorded baselines untouched.

Report the owner, caller, evidence, impact, smallest justified change and regression proof. Separate verified findings from candidates and name any checks left to CI.
