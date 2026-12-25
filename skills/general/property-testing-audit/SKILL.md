---
name: property-testing-audit
description: Find domain invariants suited to property-based tests. Use for metamorphic testing, round trips, reversal, conservation, idempotency, ordering and mutation checks.
---

# Property Testing Audit

Read AGENTS.md, CLAUDE.md and the applicable rules. Report by default. Edit only on an implementation request or in audit-tree apply mode. Narrow these starting points to the selected scope.

Find existing generators and the project’s property test library. If none exists, exercise a small deterministic input space and record the missing randomized coverage. See the [Elixir notes](references/elixir.md) for project searches.

1. Write a law in domain language. State units, preconditions, excluded states and an independent oracle. For signed balances check both absolute sign and cancellation. Reversing both signs passes cancellation alone. To find a law, try each shape in [property-shapes.md](references/property-shapes.md).
2. Generate reachable inputs, money as integer minor units, and construct decimal values exactly. Enumerate small closed alternatives, bound runs and keep database and time out of pure properties. Preserve one named edge example where useful.
3. For a metamorphic check, transform a generated input, state what changes and what stays fixed, then assert both. Examples include moving a child between parents while preserving an unrelated parent, and scaling weights at a fixed total. Anchor the relation with an independent example or oracle. A constant result can pass invariance alone. Compare amounts by numeric value when scale is irrelevant.
4. Use the project’s fixture and shrinking conventions. Record the seed and minimized input on failure. In an isolated temporary module perturb one relevant branch, confirm the intended assertion fails, then verify the real implementation passes. Classify equivalent or surviving mutants separately.

Report the owner, caller, evidence, impact, smallest justified change and regression proof. Separate verified findings from candidates and name any checks left to CI.
