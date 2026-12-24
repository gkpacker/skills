---
name: dependency-direction-audit
description: "Review dependency inversion across architectural layers. Use when domain policy imports infrastructure, UI, framework types or provider clients."
---

# Dependency Direction Audit

Read AGENTS.md, CLAUDE.md and the applicable project rules. Report by default. Edit only on an implementation request or in audit-tree apply mode.

1. Read the intended layer rules and locate composition roots. Select an operation and draw both source dependency direction and runtime call direction. Resolve aliases, generated registrations and types exposed in public signatures.
2. Trace one concrete implementation change, such as replacing a provider response type. Identify policy code that has to change solely because of that detail. Distinguish construction in the composition root from a domain dependency.
3. Compare translating at the boundary, passing a value or injecting a small consumer-owned interface. Preserve transactions, error semantics and real integration coverage. Avoid ports for every stable utility and respect deliberate framework conventions.

Report the source edge, leaked detail, affected policy, smallest change and an architecture check. Route cycles among domain peers to `context-dependency-audit`.
