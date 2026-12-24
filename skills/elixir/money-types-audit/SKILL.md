---
name: money-types-audit
description: Check Elixir money types and boundaries between integer cents, native Decimal amounts, currency conversion, percentage points and formatted strings.
---

# Money Types Audit

Read AGENTS.md, CLAUDE.md and the applicable rules. Report by default. Edit only on an implementation request or in audit-tree apply mode. Narrow these starting points to the selected scope.

```sh
rg -n '_cents\b|Decimal\.|currency|Money\.' lib
rg -n 'price|amount|total|balance|discount|refund' test
```

1. Trace source amount, currency, scale, sign, conversion date, rounding point and displayed value. Distinguish persisted prices from offers and gross amounts from signed savings. Verify zero and negative states against the actual policy.
2. Favor a named integer type for established cents APIs. Keep exact Decimal arithmetic in the ledger. Carry currency alongside amounts where it varies. Use a value object only where the constructor can enforce a real invariant. Type aliases alone cannot prevent a unit mix-up.
3. Prove the contract with independent expected amounts, a smallest-unit boundary and an inverse or conservation property where applicable. Include localized output and a real reader. Never change financial policy as a side effect of a typespec edit.

Report the owner, caller, evidence, impact, smallest justified change and regression proof. Separate verified findings from candidates and name any checks left to CI.
