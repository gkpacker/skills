---
name: law-of-demeter-audit
description: "Audit chains of navigation across ownership boundaries. Use for callers reaching through collaborators to read or mutate distant implementation details."
---

# Law of Demeter Audit

Read AGENTS.md, CLAUDE.md and the applicable project rules. Report by default. Edit only on an implementation request or in audit-tree apply mode.

1. Trace each link from the caller's input or collaborator to the final operation. Mark which object owns the relationship and which intermediate types or nullable states the caller must know.
2. Change one intermediate representation on paper. Identify the callers forced to change even though their requested fact remains the same. Check for implicit I/O on lazy relationships and different access rules along the chain.
3. Compare a query or operation on the nearest responsible owner with the current chain. Preserve missing-value semantics and batch access. Exclude fluent builders, immutable projections and stable public data structures where intermediate navigation is intentional.

Report the chain and locations, leaked dependency, plausible breaking change, proposed contract and caller-level proof. Avoid forwarding methods that repeat each hop without reducing knowledge.
