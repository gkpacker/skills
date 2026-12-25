---
name: typespec-precision-audit
description: Review imprecise Elixir contracts including bare map(), term(), any() and aliases hiding them. Use when deciding between typed maps, structs, DTOs and value objects.
---

# Typespec Precision Audit

Read AGENTS.md, CLAUDE.md and the applicable rules. Report by default. Edit only on an implementation request or in audit-tree apply mode. Narrow these starting points to the selected scope. Run from the repository root; `<skill-dir>` is this skill's directory.

```sh
elixir <skill-dir>/../typespec-coverage-audit/scripts/typespec_audit.exs --report lib
rg -n '@typep? |@opaque|defstruct|@enforce_keys' lib
```

To find a missing struct or DTO, look for the same fixed atom keys built by hand in two or more modules, and for a public function that returns five or more fixed keys to several files. Search one distinctive key (`rg -n 'shipping_cents:' lib`), then count the builders and the readers.

1. Trace one flagged value through its producer, validation, every reader, serializers and fixtures. List required and optional keys, atom versus string keys and the actual alternatives. Inspect aliases and callbacks separately. A flag alone proves no defect.
2. Keep a named map type for a stable external envelope, Ecto projection or subset of assigns. Use a struct for an internal record shared across stages, a DTO for a real boundary, and a value object with constructors when invariants matter. Reuse an existing schema or domain type where possible.
3. Model callback-dependent success values with a type variable. Preserve intentionally arbitrary provider failures and unvalidated input. Test rejected states, sensitive inspection, serialization and the downstream caller. A new type name over a bare map adds no precision. Use `nil-contract-audit` for a type that only allows nil too often.

Report the owner, caller, evidence, impact, smallest justified change and regression proof. Separate verified findings from candidates and name any checks left to CI.
