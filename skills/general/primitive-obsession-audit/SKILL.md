---
name: primitive-obsession-audit
description: "Find strings, numbers, tuples or booleans that lose domain meaning. Use when interchangeable arguments, repeated parsing or ambiguous units permit mistakes."
---

# Primitive Obsession Audit

Read AGENTS.md, CLAUDE.md and the applicable project rules. Report by default. Edit only on an implementation request or in audit-tree apply mode.

1. Trace a primitive from input through validation, storage and at least one consumer. Identify which meaning or validation guarantee disappears between layers. Try swapping same-typed arguments or mixing units using a reachable example.
2. Compare repeated normalization and predicates across construction paths. Consider a named argument for position alone, a constrained value for validation or a record for related facts. A type alias may document meaning without enforcing it.
3. Check equality, serialization, legacy values, error reporting and boundary conversions. Keep simple local scalars when a wrapper adds no guarantee. Use `money-types-audit` for monetary arithmetic and `magic-literal-audit` for unnamed constants.

Report source locations, a concrete misuse, the missing invariant, the cheapest representation that enforces it and a round-trip or rejection test.
