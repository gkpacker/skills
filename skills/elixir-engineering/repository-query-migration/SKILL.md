---
name: repository-query-migration
description: "Move Ecto queries and Repo calls out of LiveViews, resolvers, controllers, services and workers into Queries and Repository modules without changing results. Use when code queries outside the data layer or needs scoped access."
---

# Repository and Query Migration

**Assumption:** this skill assumes the project follows a two-layer data-access pattern: `{Entity}Queries` modules build composable `Ecto.Query` values, and `{Entity}Repository` modules execute them. Before starting, read the project's agent instructions and rules to confirm its actual layering. If the project keeps queries in context modules or schemas instead, follow that and use this skill only for the general principles (scoping, behavior preservation, tests).

## Inspect first

1. Read the project's data-access and tenant-scoping rules, if any.
2. Run [`scripts/find_data_access.sh`](scripts/find_data_access.sh) from the project, with optional paths (default `lib`). It only reads. Its output is a list of leads, not a verdict.
3. Inspect existing Queries, Repository, context, schema, and test modules before naming new ones.
4. Enumerate every caller and supported scope shape.
   Trace Queries callers as well as Repo calls: importing no Ecto DSL does
   not establish the boundary when a service or entrypoint still calls a
   Queries module directly. Inspect repositories without Queries references
   too; distinguish primitive persistence from a missing query owner.
5. Run the project's architecture tests for data-access boundaries, if it has
   any, for changed data-access owners. Moving function-local aliases to module
   scope can expose existing `Repo` execution that a source audit could not
   resolve. Route those calls through their owning context APIs; do not widen
   an exception inventory to keep the old execution in place.
6. Run the project's entrypoint data-access test, if any, for affected
   entrypoints. Its inventory may not cover every internal service, so retain
   the caller trace and remaining migrations in the review evidence.

## Split responsibilities

- Put composable Ecto construction in `{Entity}Queries` (for example `lib/my_app/{context}/queries/{entity}_queries.ex`).
- Use named bindings and document them in `@moduledoc`.
- Return `Ecto.Query.t()`; never call `Repo` from Queries.
- Put `Repo.all/one/get/insert/update/delete/preload` and batch persistence in `{Entity}Repository`.
- Return domain structs or explicit domain results from the Repository.
- Keep business branching and transactions in the owning context or service.
- Expose entrypoint calls through the context module; never delegate a context function directly to Queries.

Do not move business logic into a Repository. Do not leave a broad query followed by in-memory tenant filtering.

Queries may compose exported helpers from other Queries modules where the
compile-time boundary permits it. That reuse does not authorize a customer
entrypoint to bypass the facade. Existing analytics and maintenance exceptions
need their own classification; a permitted source path is not proof that its
whole workflow is centralized. Do not add a placeholder Queries module for a
repository that only executes changeset writes or preloads.

## Enforce tenant safety

- Scope every tenant-owned read and write by the supplied owner (user, account, organization).
- For a client-provided entity ID, fetch, then authorize against the entity's own owner.
- Validate every client-provided foreign key, including full lists in batch writes.
- Keep unscoped access only for clearly named global catalogs.

## Preserve behavior

Move query clauses without changing filters, ordering, preload shape, lock behavior, or transaction boundaries. Keep old context functions until every caller migrates.

## Tests

- Query tests cover observable filters, ordering, preloads, tenant isolation, and results.
- Do not assert generated SQL, Ecto AST, binding names or order, joins, or indexes when repository results prove the contract.
- Record query-plan evidence for performance work in the PR, not in ExUnit.
- Repository tests cover execution, preloads, writes, and constraints.
- Add positive and cross-tenant negative cases.

Run the project's checks and the affected tests. Report the callers that moved, the ones that remain, and what you did not run. Commit, push, or open a pull request only when asked.
