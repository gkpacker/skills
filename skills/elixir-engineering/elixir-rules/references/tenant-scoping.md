# Tenant scoping

In a multi-tenant app (workspaces, organizations, spaces, firms), every resource
belongs to exactly one tenant. Every id, foreign key, and filter from a client
(GraphQL arg, LiveView param, tool param, controller param) is attacker-chosen. A
valid session is not authorization for a row. UUIDs are not secrets. If the
project has its own tenant-scoping rule, it wins; this is the general method.

## Reads

Every query on a tenant-owned table filters by tenant, or goes through a scoped
accessor that does (`fetch_accessible_*`, `get_scoped_*`, `get_user_*`). A scope
helper that pattern-matches on several shapes (`%User{}` vs `%Workspace{}`) must
filter for every reachable shape; a `do: query` branch is a missing tenant filter.
Never `Repo.all` broadly and `Enum.filter` in memory. The only unscoped reads are
globals (system categories, catalogs, exchange rates); name them so the missing
filter is obviously intentional.

## Writes with client-supplied foreign keys

Owning the target row is not enough. Validate every attached FK (`category_id`,
`tag_id`, `account_id`, ...) against the caller before the changeset, with the
same validator the create path uses. Batch writes validate the full id list.
Row-level scoping and RLS do not catch a wrong FK.

## Single entity: resolve via its own tenant, never the active one

For one already-identified entity (`transaction(id)`, `updateGoal`, `deleteTag`):

1. Fetch by id, unscoped.
2. If the entity has no tenant (a legacy row), require the owner to be the caller.
   If it has a tenant, require the caller to belong to that tenant.
3. Only then apply status and business-rule filtering.

Filtering by the caller's currently active tenant silently 404s their own entity
in another tenant. A helper that resolves the caller's active tenant is for
defaulting a new entity's tenant on create, not for scoping access to an existing one.

## Entrypoints

- A GraphQL root that targets a tenant (explicit `tenant_id` arg, or a default to
  the caller's active tenant) authorizes it once, in one middleware, and every
  resolver under that root reads the resulting scope from the context. No root
  overwrites the scope. Only single-entity fields skip the middleware, and they
  use an accessor.
- Every resolver under the root, including nested field resolvers, passes the
  scope into the domain. The current user is for display preferences only. Passing
  the user into a function that accepts `user | tenant` aggregates across all the
  user's tenants, so sibling fields on one card disagree.
- In LiveView, resolve the active tenant once in `on_mount` and assign it; read it
  from `socket.assigns` and pass it down. A LiveComponent declares it as a
  required prop. Never fall back to a tenant id stored on the user: it is the
  mount-time value and silently writes to the wrong tenant after a mid-session switch.
- Web and GraphQL scope the feature the same way.

## Tests

Every change touching tenant-owned data gets a two-actor test: a cross-tenant
negative (actor B with actor A's id or FK is not found, nothing persisted) and a
positive companion (the caller's own id works; for the active-tenant case, an
entity in the caller's non-active tenant still resolves). When a write changes how
it rejects foreign keys, a mixed valid and foreign-key request must fail without
changing persisted state, and a request with only accessible keys must succeed.

## Checklist

- [ ] Root with a tenant arg or active-tenant default: authenticated, scoped once, nested resolvers read the scope.
- [ ] Single entity: access resolves via the entity's own tenant through an accessor.
- [ ] LiveView: tenant from `socket.assigns` (set by `on_mount` or the parent), with no user-field fallback.
- [ ] Every client-supplied FK on create and update is validated for the caller.
- [ ] No `do: query` branch in a scope helper for a reachable shape.
