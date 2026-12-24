---
name: schema-responsibility-audit
description: Find persistence models, schemas and facades that hold logic of other modules. Use for god models, a schema with business rules, a facade full of private functions, a table with too many concerns, a polymorphic relation (a kind plus an id, or a column group per kind), or to plan which cluster to move out of a large module.
---

# Audit schema and facade responsibilities

Read AGENTS.md, CLAUDE.md, and the project's layering, data-access, naming and
boundary rules. Report first. Apply only on an implementation request or in
audit-tree apply mode.

## Measure

Find model declarations, persistence mappings and public facades. Count public operations, lines and commits per file over the same period. For example, use `git log --since="6 months ago" --format=%H -- <file>`. See the [Elixir notes](references/elixir.md) for the inventory commands.

Size and churn rank the reading order. They are not findings.

## Classify a schema

Group public operations according to the project’s model conventions. For a persistence-only schema, use the following defaults.

| Group | Stays in the schema |
|---|---|
| Fields, associations, local validation | Yes |
| Predicate or value over its own fields | Yes |
| Reads another schema, a context, the clock or a setting | No: service or value module |
| Matching, hashing, scheduling or slot arithmetic | No: the module that owns that algorithm |
| Provider value normalization | No: the translator |
| Label, variant, display name | No: see [presentation-boundary-audit](../presentation-boundary-audit/SKILL.md) |

For a wide table, group the fields by concern (identity, billing, attribution,
preferences, lifecycle stamps, virtual request state) with counts. Name the
seam for each group: a separate validator, an embedded value, or its own table. A
new table is a product and migration decision; report the seam only.

## Find polymorphic relations

The default is one join table or nullable reference per target with a real
foreign key, unless the project decides otherwise. Skip relations the project
already reviewed.

Compare model declarations with migrations and live constraints where available. Look for type/ID pairs, conditional checks and nullable target columns. See the [Elixir notes](references/elixir.md) for project searches.

| Shape | Finding when |
|---|---|
| A kind and an id without a foreign key | The id names a row that the application owns |
| A nullable column group per kind | Each group describes a different target, not a state of the same row |
| Several nullable foreign keys, one filled per row | A new kind adds a column |
| Fields copied from the target | The surface must show the current value |

Not findings: a provider's id, an audit log that outlives its target, and a
snapshot that a legal or billing record needs. For each finding give the join
tables, the row count per kind (from authorized reads), and the readers that change.

## Classify a facade or large module

List the function clusters with line ranges and public entry points. For each
cluster record which private helpers only it uses, which callers reach it, and
whether an owner already exists in the context directory.

- A facade that implements: move the cluster and retain the public forwarding method.
- A Queries module: cluster by consumer (page, aggregates, sync, rules).
- A service with several actions: one service per action.
- A flat facade over many modules: name the natural contexts. Sub-facades
  that only forward calls are not a repair.

## Decide

For each move give the destination (an existing module first), the helpers
that travel, the callers that change (none when the delegate stays), and the
tests that already prove the behavior. State what stays whole and why: one
pipeline, one state machine, or one transaction boundary is cohesive at any
size. Rank by mixed responsibilities times churn.

A move is pure: no logic edit, no public rename, same query shapes. After it,
compare `wc -l` with the report and tighten any size ratchet the project keeps.
Hand context splits to
`domain-boundary-audit` and dependency
cycles to [context-dependency-audit](../context-dependency-audit/SKILL.md).
