---
name: magic-literal-audit
description: Find magic strings and magic numbers in Elixir code and give each one a named owner. Use for a repeated string literal such as "pending" or "paid", a closed set stored or compared as a string that should be an atom, and an unnamed threshold, limit, window or percentage in the code.
---

# Audit magic literals

Read AGENTS.md, CLAUDE.md, and the project's rules on rule ownership and
reachable states when it has them, then the rules of the requested area. Report first. Apply only on an
implementation request or in audit-tree apply mode.

A magic literal is a value whose meaning lives in the reader's head: the string
`"pending"` compared in twenty files, or a `45` that is a day window in one module
and a percentage in the next.

## Find candidates

Count before reading. A literal in one file is local; rank by files, not hits.

```sh
rg -oN --no-filename '(==|!=|in|:)\s+"[a-z][a-z_]{2,24}"' lib -g '*.ex' -g '*.heex' | rg -o '"[a-z_]+"' | sort | uniq -c | sort -rn | head -60
rg -n 'validate_inclusion\(:\w+, (~w|\[")' lib
rg -n 'field :\w+, :string' lib | rg 'status|type|kind|period|cycle|source|reason|frequency|role|mode|state'
rg -n 'String\.to_(existing_)?atom|Atom\.to_string|to_string\(\w+\) ==' lib
rg -n '(<=?|>=?|==)\s*\d{2,}\b|Date\.add\(\w+, -?\d{2,}\)|Decimal\.new\("0?\.\d+"\)|\* 0\.\d+|div\(\w+, \d{2,}\)' lib
rg -n '@\w+ \d+$|@\w+ Decimal\.new' lib | sort -t' ' -k2 | head -80
```

Skip Gettext msgids, log messages, map keys of a provider payload inside its
translator, GraphQL enum declarations, CSS classes, and test fixtures.

## Classify each literal

Trace one value from where it enters (form, GraphQL, provider, column) to each
place that reads it. Write one row per vocabulary or number.

| Kind | Evidence | Repair |
|---|---|---|
| Closed set as string | The code enumerates every value; a `validate_inclusion` or a `case` with string clauses | `Ecto.Enum` on the field and atoms in the domain. A `:string` column keeps its stored values, so no migration. Parse once at the transport |
| Closed set, no owner | The same list in several modules | One function on the owning schema (`Order.statuses/0`); `Ecto.Enum`, typespec and GraphQL enum read it |
| Open set | Provider label, slug, ID, user text | Keep the string. Name a value the code branches on at the translator |
| Wire value | JSON, GraphQL, URL param, job argument | Stays a string on the wire; convert at the boundary with an explicit map, never `String.to_atom/1` |
| Unnamed number | A threshold, limit, window, rate or percentage with a product meaning | A module attribute or a function with a unit in the name (`@stale_after_days 45`) at the rule's owner |
| Repeated number | The same named meaning in two modules | One owner; the other calls it. A different value is another concept or a drift |
| Not magic | `0`, `1`, `100` in a percentage, an index, a format width | Leave it |

For a string to atom conversion, check every representation before proposing
it: the column type and its stored values, JSON and Oban arguments (atoms
arrive as strings after a round trip), GraphQL enum values, cache keys,
analytics properties, and pattern matches on the old string in `lib` and
`test`. GraphQL stays additive: the wire value does not change.

Prove a drift with one input both sites can receive. Reject a
"constants" module that only holds values: a value lives beside the rule that
uses it.

Rank money thresholds and access decisions first, then by file count. Report
the vocabulary or number, its owner, every site, the stored and wire forms,
the migration unit (one vocabulary per PR), the tests to keep, and the
guard that stops a new copy. Hand the union type design to
[atom-modeling-audit](../atom-modeling-audit/SKILL.md), atom creation from input to
[atom-safety-audit](../atom-safety-audit/SKILL.md), and a predicate behind a literal list to
[rule-owner-audit](../rule-owner-audit/SKILL.md).
