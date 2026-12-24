# Data access: Queries, Repository, facade

## Two-layer pattern

| Layer | Naming | Calls Repo? | Returns |
|-------|--------|-------------|---------|
| **Queries** | `{Entity}Queries` in `queries/` | NEVER | `Ecto.Query.t()` |
| **Repository** | `{Entity}Repository` | YES | Domain structs |

Call flow: Web -> Facade -> [Sub-context ->] Repository -> Queries. A
sub-context owns `Repo.transact`. Analytics may call `Repo` directly for
one-off aggregations. When the project uses the `boundary` library, it
enforces this flow: a `*Repository` is private to its boundary and the web
layer cannot call `Repo`.

Example: `MyApp.Finance.Queries.TransactionQueries`, `MyApp.Categories.CategoryRepository`.

**Queries:** named bindings always; document the bindings in `@moduledoc`; no
doctests for DB functions. Compose a read from small named steps (root, scope
dynamic, `maybe_*` filter, `ensure_*_join`, terminal). Compose independent and
nested queries the same way: keep `from` to the named source and apply
operations through steps. Reuse the entity owner's Queries root and filters in
helper contexts before you define another predicate; otherwise identity rules
get duplicated. Extend an already named query directly, without another
`from(..., as: ...)`: Ecto rejects assigning the root alias twice at runtime.

**Repository:** owns upsert logic and batch operations. No business logic, no
`Repo.transact`. A repository never invalidates caches; the facade or service
does that after a successful write.

**Facade:** the context module is the only module outside callers use. For pure
data access with no domain decision, the facade calls the Repository directly.
A sub-context (service) exists only when it owns real logic: a transaction
boundary, a workflow, or a domain decision. Never add a pass-through function
or module that only forwards to the Repository or renames a `Repo` function.

**Facade growth:** a growing facade is pressure to split the domain. When the
public functions cluster into separable concerns (for example CRUD vs
analytics), split them into separate contexts with their own facades. Do not
hide the size behind pass-through modules.

**Direct `Repo.*` in sub-contexts is fine:** a sub-context may call
`Repo.insert`, `Repo.update`, `Repo.delete`, and `Repo.transact` on a
changeset it built. The "Queries never call Repo" rule constrains Queries
modules only.

Query construction and query execution are separate ownership checks. Entrypoints
consume executed domain results through the facade; they do not call Queries or
repositories directly. Do not infer compliance from a repository's name or one
Queries call. Put shared predicates and composite reads in the owning Queries
module. Changeset writes and preloads do not need a placeholder Queries module.

**LiveViews:** never use `defdelegate` for shared helpers. Use `import`, so bare
function names work in HEEx templates.

## No raw SQL

Application and test code use Ecto schemas and the Ecto query DSL. Do not pass
raw SQL strings to `Repo.query`, `Repo.query!`, or `Ecto.Adapters.SQL.query`.

Reserve `fragment` for a narrow expression Ecto cannot express. Keep that SQL
text a literal string or a literal module attribute so a SQL safety audit can
check it. Tests force a later write to fail with a domain error or a
changeset, not with a SQL function or trigger.

## Cross-context rules

- Go through the facade: `MyApp.Finance.list_user_transactions(user)`, never `MyApp.Finance.Transactions.list_user_transactions(user)`.
- Reference other contexts by ID only; do not import their schemas into business logic.
- Write operations stay within the owning context.
- For shared transactions, the caller's `Repo.transact` owns the boundary.

## Anti-corruption layer for external APIs

Domain facades do not depend on provider modules; providers depend inward on
domain services. Every integration is a Behaviour (port), an Adapter (the HTTP
client), and a Translator that maps API data to domain structs. For example,
`PaymentGatewayBehaviour` + `StripeClient`, or `ClientBehaviour` + `Client` +
`TransactionTranslator`.

A provider identifier is not a domain value even when it looks like one. A
messaging provider's sender ID can be a normalized form of the phone number the
user typed (a different digit count, a dropped prefix). Translate at the
boundary and let the domain match every form the provider can send; never make
the domain aware of the provider's dialect.

## Oban jobs

See [thin workers](thin-workers.md) for worker structure and
[atomic service writes](atomic-service-writes.md) for enqueue atomicity and uniqueness.
