---
name: kiss-audit
description: "Review existing behavior for a simpler equivalent implementation. Use for unnecessary indirection, multiple representations and elaborate control flow."
---

# KISS Audit

Read AGENTS.md, CLAUDE.md and the applicable project rules. Report by default. Edit only on an implementation request or in audit-tree apply mode.

1. Pick a real operation. Write its externally visible obligations, including failure order, access checks, ordering, effects and resource bounds. Follow it from a caller to the result.
2. Sketch the smallest implementation that meets those obligations. Try collapsing a map-to-list-to-map round trip, combining equivalent branches or replacing a local framework with an existing primitive. Count decisions and representations the caller must understand.
3. Try to disprove equivalence. A one-line lookup may drop duplicate keys or lose order. An extra layer may enforce tenant scope, isolate I/O or support a second caller. Keep such obligations explicit. Send hypothetical future requirements to `yagni-audit`.

Report the original path with source locations, simpler sketch, counterexample checked, trade-off and parity test. Reject a shorter version that hides a decision or increases runtime cost.

When a repair moves, merges, splits or rewrites code, follow [safe-refactor.md](../audit-tree/references/safe-refactor.md): check the tests of each function it changes, and report what is wrong today separately from what the refactor helps.
