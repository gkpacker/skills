---
name: atom-modeling-audit
description: Decide when Elixir values should use strings, closed atom unions or Ecto.Enum. Use for duplicated enum parsers, broad atom() types and inconsistent wire-to-domain conversions.
---

# Atom Modeling Audit

Read AGENTS.md, CLAUDE.md and applicable rules. Report by default. Edit only on an implementation request or in audit-tree apply mode.

```sh
rg -n 'atom\(\)|Ecto\.Enum|to_existing_atom|Atom\.to_string' lib
# then every spelling of one vocabulary, for example:
rg -n 'OrderStatus|change_status|order_status' lib test
```

1. Trace one vocabulary from the API, UI, provider or database through validation to the actual consumers. Record supported values, which owner can extend them and how unknown values are handled. Distinguish map keys from field values.
2. Prefer explicit atom unions for small closed internal decisions. Keep opaque IDs, provider-defined labels, localized text and other open sets as strings. Reuse existing registries, domain types and changesets. Consider `Ecto.Enum` only for a closed persisted set with verified dump and load mappings. Check the DB, JSON and GraphQL representations before proposing changes.
3. Look for overlapping string lists, enum definitions and repeated conversions. Compare how each surface parses the same preset (for example a LiveView param helper and a GraphQL enum). A free-form variant such as a custom date range can have a distinct representation. Share parsing only where the accepted sets and semantics agree.
4. Check that every supported wire value reaches the intended variant and round-trips where promised. Exercise missing, unknown and unrelated existing atoms. Route atom creation risks to [atom-safety-audit](../atom-safety-audit/SKILL.md).

Report the vocabulary owner, current and proposed types, compatibility constraints, consumer evidence and regression plan. Leave intentionally open sets alone.
