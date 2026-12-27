---
name: elixir-types-audit
description: Audit public Elixir types, constructors, @enforce_keys and @opaque value objects. Use for invalid states, units and mismatched success or error tuples.
---

# Elixir Types Audit

Read AGENTS.md, CLAUDE.md and the applicable rules. Report by default. Edit only on an implementation request or in audit-tree apply mode. Narrow these starting points to the selected scope.

```sh
rg -n 'defstruct|@enforce_keys|@opaque|@type(p)? t |def (new|around)\(' lib
rg -n '%MyApp\.PriceRange\{|PriceRange\.' lib test   # repeat for each type under review
```

1. Enumerate construction paths, units, fields, optional states, callback returns and matching callers. Compare specs to actual reachable values, including nil, unloaded associations and errors. Remember that required keys allow nil and do not validate values. Use `nil-contract-audit` to review `| nil` across a scope.
2. Use @opaque only for a representation private to the owner. Search aliases, direct field access, literals, pattern matches and tests. Keep structs transparent where callers must inspect fields. Avoid accessors added just to hide a map.
3. Exercise constructors and decisions at the public boundary with adjacent valid and invalid values. Keep type checks in CI and distinguish static guarantees from runtime validation. Route storage transformations to ecto-types-audit.

Report the owner, caller, evidence, impact, smallest justified change and regression proof. Separate verified findings from candidates and name any checks left to CI.
