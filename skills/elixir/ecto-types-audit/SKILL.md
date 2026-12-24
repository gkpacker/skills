---
name: ecto-types-audit
description: Audit custom Ecto.Type and parameterized types. Use for database representations, embedded values, redaction, legacy data and storage round trips.
---

# Ecto Types Audit

Read AGENTS.md, CLAUDE.md and the applicable rules. Report by default. Edit only on an implementation request or in audit-tree apply mode. Narrow these starting points to the selected scope.

```sh
rg -n '(use|@behaviour) Ecto\.(Parameterized)?Type|def (cast|dump|load|embed_as|equal\?)\(' lib
rg -n 'field :\w+, [A-Z][\w.]+' lib   # then search lib and test for each custom type name
```

1. List each schema field, accepted input, canonical value, persisted representation, embeds and legacy rows. Compare callback arities and @impl declarations. Distinguish public Ecto.Type null handling from invoking a callback directly.
2. Exercise cast, dump and load for current, legacy, null and invalid values. Check JSON round trips for embeds, equality for changed fields and any normalization. One-way hashes require a no-double-hashing assertion instead of an inverse.
3. Trace storage compatibility and avoid creating atoms from arbitrary strings. Check actual persistence when the adapter changes representation. Require evidence of repeated conversion or a storage invariant before adding a type. Record whether a data migration is necessary.

Report the owner, caller, evidence, impact, smallest justified change and regression proof. Separate verified findings from candidates and name any checks left to CI.
