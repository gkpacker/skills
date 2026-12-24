---
name: composable-queries
description: "Write or refactor Ecto queries as pipelines of small, named-binding steps instead of one large `from`. Use to add a filter, a count, a page or a lock variant, remove duplicated `where` clauses or break up a large query."
---

# Composable Queries

A Queries module exposes a vocabulary of query steps. A read is a pipeline of
those steps, assembled in the Queries module and executed by the Repository.
This skill assumes a project that separates Queries modules (build queries)
from Repositories (run them), for example
`lib/my_app/{context}/queries/{entity}_queries.ex`. When the project uses
plain contexts, apply the same steps to private query functions in the context
and do not add the layers. When a query still lives in a service, LiveView, or
resolver, move it to its owner first without changing its behavior.

The project's CLAUDE.md commands take precedence over the plain `mix` commands
here. Read the project's `.claude/rules/` for data access and tenant scoping,
before you compose a query over tenant-owned data. The project's rules win
over this skill.

## Inspect first

1. Read the whole target Queries module. Collect every public step, the
   named bindings in `@moduledoc`, and the private `maybe_*`, `ensure_*`,
   and `*_dynamic` helpers.
2. Grep the Repository and every caller of the function you touch:
   `rg -n "EntityQueries\.(fun_a|fun_b)" lib test`.
3. Find result and caller tests for the table. Follow
   `design-elixir-tests`, when installed, before adding or replacing coverage.
4. Decide the base: an existing `base_query/1` or `for_*` root, not a new
   `from`.

Apply composition to every composite query, including independent reads,
nested subqueries, and private helpers. Do not stop after removing repeated
predicates. A `from` establishes a named source; filters, joins, ordering,
preloads, updates, and projections follow as composable steps. A single
predicate, join condition, or terminal expression may span several lines.
Do not hide a multi-operation `from` inside a new helper.

Search the owning entity's Queries module before rebuilding its root or
predicate in another module. If `UserQueries.by_email/1` exists, an admin
search starts from it; it does not define its own email filter. Reuse an
unfiltered entity root when a narrower helper adds different lifecycle or
visibility rules. Keep an explicit atomic root only when its correlation
alias or source shape differs, and document that reason in the audit.

## Separate composition from ownership

A complete composition scan does not prove that data access follows the
Repository boundary. Audit both directions when the request covers a domain
or the codebase:

- Inventory calls to Queries modules across `lib/`, including aliased calls
  and function captures. Classify other Queries modules, repositories,
  analytics, operator code, and domain or transport callers separately.
- Inspect every affected Repository, not only files that already mention
  Queries. Distinguish query-backed reads from schema lookups, changeset
  writes, preloads, and batch persistence. One Queries call does not prove
  that every read uses the shared vocabulary; a write-only repository does
  not need an empty Queries module.
- Record permitted exceptions and remaining migrations separately. Report
  construction or execution in the wrong owner, and workflows that callers
  duplicate, as separate work. Do not create a pass-through service for a single read.

Run the project's data-access architecture tests, if it has any, for the
affected boundaries. Read their source scopes and exceptions before claiming
complete enforcement. Static counts and a clean `from` scan are inventory
evidence, not proof of ownership, query results, runtime behavior, or speed.

## The vocabulary

Every Queries module is built from five kinds of function. Name each by its
kind so readers know what it returns and where it sits in a pipeline.

| Kind | Shape | Returns |
|------|-------|---------|
| Root | `for_owner(owner)`, `base_query(scope)`, `by_id(id)` | `Ecto.Query.t()` with the primary `as:` binding |
| Scope dynamic | `visible_in_scope(scope)` | `Ecto.Query.dynamic_expr()` |
| Filter step | `not_archived(query)`, `for_account(query, id)` | `Ecto.Query.t()` |
| Join guard | `ensure_account_binding(query)` | `Ecto.Query.t()` |
| Terminal | `select_daily_totals(query, basis)`, `count_query(scope, filters)` | `Ecto.Query.t()` with `select`, `group_by`, `order_by`, `limit`, or `lock` |

A pipeline reads root, scope, filters, joins, terminal. Keep that order in the
public composite function so the shape is obvious:

```elixir
def count_query(scope, %OrderFilters{} = filters) do
  scope
  |> base_query()
  |> apply_filters(OrderFilters.put_date_basis(filters, scope), :count)
  |> select([order: o], count(o.id))
end
```

## Rules for each step

### Named bindings, always

- Every root sets `as:` on its primary source and on every join. Every step
  references bindings by name: `where(query, [account: a], ...)`. Positional
  bindings break the moment a caller adds a join before the step.
- Document every binding a module can produce in `@moduledoc` under
  `## Named Bindings`, with "(when joined)" for optional ones.
- Compose an already named root directly. Do not wrap it in
  `from(row in query, as: :same_alias)`: Ecto rejects assigning its alias
  again, even when the name is identical. Execute the affected caller query
  to catch this runtime builder error; compiling the helper is insufficient.
- Extend a query with `from([account: a, connection: c] in base_query(), ...)`
  when you need several bindings in one clause. Prefer the pipe form for one
  binding.

### Scope is one dynamic, resolved once

- A scope step accepts the supported scope shapes (for example `%Org{}` or
  `%User{}`) and returns a `dynamic/2`. The root applies it with
  `where: ^visible_in_scope(scope)`. Declare a `@typep scope` once at the top
  of the module and use it in every `@spec`.
- Resolve a scope to literal ids (a preloaded id list) in the scope producer,
  and let the clause match that list. Do not fall back to a subquery inside
  an OR arm; an unresolved scope crashes on purpose.
- A single-arm `in subquery(...)` predicate is fine. An `or` across a
  subquery arm and a column arm blocks index use.
- A filter step never pattern-matches on the scope. If a step needs to know
  the scope, it is a root, not a filter.

### Filters are `maybe_*` with a no-op head

```elixir
defp maybe_filter_by_type(query, nil), do: query
defp maybe_filter_by_type(query, type), do: where(query, [order: o], o.type == ^type)

defp maybe_filter_tags(query, [], _mode), do: query
defp maybe_filter_tags(query, ids, :join_tags), do: filter_by_tags(query, ids)
defp maybe_filter_tags(query, ids, :subquery_tags),
  do: where(query, [order: o], o.id in subquery(tag_order_ids_query(ids)))
```

- The first head matches the "not set" value (`nil`, `[]`, `:all`) and
  returns the query untouched. The public step (`not_archived/1`,
  `filter_by_tags/2`) stays unconditional; the `maybe_*` wrapper owns the
  dispatch on the filter value.
- Dispatch an enum filter by clause, not by `if`:
  `maybe_filter_archived(query, :exclude), do: not_archived(query)`.
- Read filter values from a typed struct (`OrderFilters`), never from a bare
  keyword with `Keyword.get/3` defaults spread across steps. Derive values
  that depend on the scope (`put_date_basis/2`) once in the composite
  function, before the pipeline.
- Keep a list-vs-count divergence explicit through a mode argument
  (`:join_tags` vs `:subquery_tags`): a has-many join multiplies rows for a
  count or a sum, so the aggregate variant filters through
  `id in subquery(...)` while the list variant joins for the preload.

### Join guards are idempotent

```elixir
defp ensure_account_binding(query) do
  if has_named_binding?(query, :account),
    do: query,
    else: join(query, :inner, [order: o], a in assoc(o, :account), as: :account)
end
```

- A step that needs a binding the root may or may not have calls
  `ensure_*_join/1` first. Two filters that both need `:account` then
  compose without a duplicate join.
- A per-row aggregate lookup is a `:left_lateral` join on
  `parent_as(:account).id` with `on: true`. PostgreSQL does not push the join
  condition into a `GROUP BY` derived table, so that form aggregates the whole
  child table. Index the correlated column. Keep the derived table only when
  the outer query needs most of the child rows.

### Variants come from `exclude/2`, not a copied root

- A count, totals, or lock variant of a listing reuses the listing pipeline
  and strips what it must: `exclude(query, :order_by)` before a count,
  `exclude(query, :select)` before a new terminal select,
  `exclude(query, :preload)` before an aggregate. Expose the common ones as
  named steps (`without_ordering/1`).
- A page-id query (`page_ids_query/3`) is a lean variant: root, scope,
  filters, `select: o.id`, order, limit. The Repository hydrates survivors
  by primary key. Do not carry the preload join tree through `ORDER BY` +
  `LIMIT`.

### Terminal selects

- Interpolate one key per `select` and chain `select_merge/3` for the rest.
  `select(^%{a: ..., b: ...})` emits columns in map order, which OTP does not
  sort, so the SQL column order can change between boots.
- Bind a computed column once as a `dynamic/1`, then reuse it in `select`,
  `group_by(^[day])`, and `order_by(^[asc: day])`.
- Copy an existing money or `COALESCE` fragment from the module; do not write
  a second one that can drift.
- A `lock: "FOR UPDATE"` query is its own root (`lock_account_query/1`),
  selects only the id, and is called from a Repository function whose name
  says `lock`.

### Fragments and raw SQL

- A `fragment/1` holds a literal string or a literal module attribute so a
  SQL-safety audit can check it. Never interpolate.
- Never start a fragment subquery with `WITH`; wrap it in
  `SELECT * FROM (...) AS alias`.
- A fragment select returns UUIDs as 16-byte binaries. Call
  `Ecto.UUID.load!/1` before an `in` query.

### Visibility filters

- A user-facing or derived read composes the project's visibility step (for
  example a `visible/1` filter) on the owning binding. A sync or maintenance
  read that must see hidden rows says so in a comment above the root.
- Analytics-only filters (ignored, excluded-from-reports) live in the
  analytics terminal or composite, never in `base_query/1`. List views show
  every row.

## Refactor an existing monolith

1. Identify the observable contract and its current result and caller tests.
   Add characterization coverage for uncertain scope, lifecycle, ordering,
   preload, or calculation behavior before moving it. Keep query-plan or SQL
   evidence in review artifacts when performance requires it.
2. Extract the root first: the `from` with `as:` and the scope `where`.
3. Move each `where` into a `maybe_*` or named filter step. Keep the
   predicate text identical; moving a clause must not change filters,
   ordering, preload shape, or lock behavior.
4. Replace any duplicate `join` with an `ensure_*_join/1` guard.
5. Rebuild the public function as the pipeline and delete the old body.
6. Run the affected query, Repository, and caller tests, and the tests of every
   caller of a shared Queries function. Extending a named root must execute
   through its real caller; compilation alone cannot detect duplicate alias
   assignment.

## Do not

- Do not add a `defp fun([]), do: ...` head when every caller already
  returns on `[]` before the call; the compiler reports it unused and CI with
  warnings-as-errors fails. Add the no-op head only when the step is reached
  with that value.
- Do not put an `or` across a subquery arm and a column arm in a scope
  dynamic. Every OR arm is a plain indexed column with a literal list.
- Do not build an `account_id in subquery(...)` anchor for a user-scoped
  read that filters by time; resolve the ids to a literal list first.
- Do not call `Repo`, a feature-flag client, or any network from a Queries
  module. A step that needs a flag takes its value as an argument.
- Do not return two shapes from one step (a query from one clause and a
  dynamic from another). One function, one return type.
- Do not write doctests for a Queries function; an `## Examples` block in
  `@doc` is prose only.
- Do not test generated SQL, binding names, join order, or Ecto AST in ExUnit
  when returned results prove the contract. Keep
  structural and query-plan evidence in audit or benchmark artifacts.

## Tests

- Prove each observable filter and composition contract through query or
  Repository results in the matching subject tests. Reuse existing coverage
  when it detects the regression; do not add a mechanical test per helper.
  Prove composition: `for_user(id) |> by_id(order.id) |> Repo.all()`.
- Each tenant-scoped root gets a cross-tenant negative and a positive
  companion for the caller's own rows.
- A new multi-arm scope predicate gets result coverage for every authorized
  arm and cross-tenant exclusion. Record sargability evidence separately
  when the change needs a performance check.
- A `maybe_*` step with a no-op head gets one test per head.
