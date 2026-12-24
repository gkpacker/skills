---
name: magic-literal-audit
description: Find magic strings, numbers and duplicated closed sets. Use for unexplained thresholds, units, business states and wire values compared throughout the code.
---

# Audit magic literals

Read AGENTS.md, CLAUDE.md, and the project's rules on rule ownership and
reachable states when it has them, then the rules of the requested area. Report first. Apply only on an
implementation request or in audit-tree apply mode.

A magic literal is a value whose meaning lives in the reader's head: the string
`"pending"` compared in twenty files, or a `45` that is a day window in one module
and a percentage in the next.

## Find candidates

Search comparisons, validation lists, defaults and arithmetic for literal values. Group by distinct files and inspect even a single occurrence when a unit or policy is unclear. See the [Elixir notes](references/elixir.md) for project searches.

Skip translation keys, log messages, map keys of a provider payload inside its
translator, GraphQL enum declarations, CSS classes, and test fixtures.

## Classify each literal

Trace one value from where it enters (form, GraphQL, provider, column) to each
place that reads it. Write one row per vocabulary or number.

| Kind | Evidence | Repair |
|---|---|---|
| Closed set as string | All valid values are known and callers compare raw text | Parse once into a validated enum, union or named set at the boundary |
| Closed set, no owner | The same options in validation, persistence and presentation | Derive them from one domain definition and test mappings that must stay independent |
| Open set | Provider label, slug, ID, user text | Keep the string. Name a value the code branches on at the translator |
| Wire value | JSON, GraphQL, URL param, job argument | Preserve the external representation and map supported values explicitly at the boundary |
| Unnamed number | A threshold, limit, window, rate or percentage with a product meaning | A constant or function with a unit in the name (`stale_after_days = 45`) at the rule's owner |
| Repeated number | The same named meaning in two modules | One owner; the other calls it. A different value is another concept or a drift |
| Not magic | `0`, `1`, `100` in a percentage, an index, a format width | Leave it |

Check persisted rows, serialized jobs, caches, analytics, client contracts and tests before changing a representation. Round-trip legacy and unknown values. Avoid merging unrelated rules that happen to use the same number.

Prove a drift with one input both sites can receive. Reject a
"constants" module that only holds values: a value lives beside the rule that
uses it.

Rank money thresholds and access decisions first, then by file count. Report
the vocabulary or number, its owner, every site, the stored and wire forms,
the migration unit (one vocabulary per PR), the tests to keep, and the
guard that stops a new copy. Hand shared policy decisions to `rule-owner-audit`.
