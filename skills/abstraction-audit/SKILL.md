---
name: abstraction-audit
description: Find missing shared concepts and oversized dependencies in Elixir code. Use for duplicated decisions, parallel parameter lists, provider payloads reused across destinations, and tests copying a large facade to replace one operation.
---

# Audit shared abstractions

Read AGENTS.md, CLAUDE.md, the project's rules for shared helpers and for
test-only production code (when it has them), and the rules for the requested
area. An audit produces findings. Only a separate implementation request or
audit-tree apply mode permits edits.

## Find candidates

Run from the repository root (`<skill-dir>` is this skill's directory), passing
facade source paths in scope.

```sh
elixir <skill-dir>/scripts/interfaces.exs lib/my_app/{orders,billing}.ex
rg -n 'Mimic\.(copy|stub)|Mox\.defmock|expect\(' test
```

The script counts explicit public name/arity pairs, including defaults.
Macros can generate additional exports. Compare with the current compiled
module only when that build matches the checkout. For each copied module,
trace test aliases, imported stubs and expectations, and the paths through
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
splits to [domain-boundary-audit](../domain-boundary-audit/SKILL.md) and
workflow copies across transports to `entrypoint-centralization-audit` when
installed. Do not report the same repair under two owners.
