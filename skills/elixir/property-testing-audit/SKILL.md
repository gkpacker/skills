---
name: property-testing-audit
description: Find domain invariants suited to ExUnitProperties and StreamData. Use for metamorphic testing, round trips, reversal, conservation, idempotency, ordering and mutation checks.
---

# Property Testing Audit

Read AGENTS.md, CLAUDE.md and the applicable rules. Report by default. Edit only on an implementation request or in audit-tree apply mode. Narrow these starting points to the selected scope.

```sh
rg -n 'use ExUnitProperties|@moduletag :property|check all' test
rg -n 'Decimal\.(add|sub|mult|div)|def (total|split|allocate|merge|encode|decode|parse|reverse|normalize)\w*' lib
```

1. Write a law in domain language. State units, preconditions, excluded states and an independent oracle. For signed balances check both absolute sign and cancellation. Reversing both signs passes cancellation alone.
2. Generate reachable inputs, money as integer minor units, and construct Decimal values exactly. Enumerate small closed alternatives, bound runs and keep database and time out of pure properties. Preserve one named edge example where useful.
3. For a metamorphic check, transform a generated input, state what changes and what stays fixed, then assert both. Examples include moving a child between parents while preserving an unrelated parent, and scaling weights at a fixed total. Anchor the relation with an independent example or oracle. A constant result can pass invariance alone. Compare amounts with Decimal.equal?/2 when the scale is irrelevant.
4. Follow `design-elixir-tests`, when installed, for fixtures and shrinking. Record the seed and minimized input on failure. In an isolated temporary module perturb one relevant branch, confirm the intended assertion fails, then verify the real implementation passes. Classify equivalent or surviving mutants separately.

Report the owner, caller, evidence, impact, smallest justified change and regression proof. Separate verified findings from candidates and name any checks left to CI.
