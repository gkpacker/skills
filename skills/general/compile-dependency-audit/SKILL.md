---
name: compile-dependency-audit
description: Review build dependencies and incremental recompilation. Use for rebuild fan-out, dependency cycles, generated sources and changes to public interfaces.
---

# Compile Dependencies Audit

Read AGENTS.md, CLAUDE.md and the applicable rules. Report by default. Edit only on an implementation request or in audit-tree apply mode. Narrow these starting points to the selected scope.

Use the build tool’s dependency graph and rebuild diagnostics. Compare a no-op build, a private implementation edit and a public API edit using existing traces or isolated builds. See the [Elixir notes](references/elixir.md) for project searches.

1. Match revisions, compiler versions, build flags, caches and dependencies. Reuse existing CI evidence. Avoid concurrent builds in a shared tree.
2. Compare direct and transitive consumers, cycle membership and invalidated targets. Separate runtime imports from build inputs. Trace one unexpected rebuild to a specific import, header, generated file or build rule.
3. Check for missing invalidations as well as excess work. Compare incremental and clean outputs when possible. Preserve resource tracking and build validation. Report graph changes separately from measured time.

Report the owner, caller, evidence, impact, smallest justified change and regression proof. Separate verified findings from candidates and name any checks left to CI.
