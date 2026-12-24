---
name: abstraction-audit
description: Find missing shared concepts and oversized dependencies across modules and services. Use for duplicated decisions, parallel parameter lists, provider payloads reused across destinations, and tests copying a large facade to replace one operation.
---

# Audit shared abstractions

Read AGENTS.md, CLAUDE.md, the project's rules for shared helpers and for
test-only production code (when it has them), and the rules for the requested
area. An audit produces findings. Only a separate implementation request or
audit-tree apply mode permits edits.

## Find candidates

Inventory the public API of each facade and the subset each client uses. Compare declared and generated exports with the project’s symbol index or current build. Look for mocks that replace an entire service to control one call. See the [Elixir notes](references/elixir.md) for the bundled export counter.

For each copied module, trace test aliases, imported stubs and expectations, and the paths through
the public API. A service already used in production can be a smaller double.
Preserve the actual authorization, routing and error mapping under test.

Look for a decision that changes together in multiple places. Trace e.g.
the same charge ID reaching two workers, a recovery condition in both sync
and webhook paths, formatting imported from the web layer into a worker, or
a filter draft copied through multiple component layers. Follow reads as well
as writes and inspect one failure case per caller.

## Decide

For each candidate write two rows, one per real caller, with owner, inputs,
units, defaults, scope, decision, side effects, retry semantics and proof.
Then propose the smallest shared contract or retain the differences.

- Share the normalized fact when destinations have different failure policies.
- Keep local UI editing separate from applied query state. Retain change tracking.
- Distinguish an accepted public value from a private repository or service.
  Do not trade a facade for direct calls into its internals.
- Reject abstractions that only rename a call, require caller flags or exist
  only for a test. Size and similar spelling are leads, never sufficient proof.

Report source and caller locations, a counterexample to over-sharing, a
migration unit, the expected reduction and the tests to keep. Hand context
splits to `domain-boundary-audit` and
workflow copies across transports to [entrypoint-centralization-audit](../entrypoint-centralization-audit/SKILL.md). Do not report the same repair under two owners.

When a repair moves, merges, splits or rewrites code, follow [safe-refactor.md](../audit-tree/references/safe-refactor.md): check the tests of each function it changes, and report what is wrong today separately from what the refactor helps.
