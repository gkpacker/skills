# Migration Safety Patterns

Every migration must be safe to run against a live production database while
the previous release is still serving traffic. If the project uses a safety
checker such as `excellent_migrations` (`mix excellent_migrations.check_safety`)
or `strong_migrations`, run it and fix its findings rather than silencing them;
the patterns below cover what those tools do and do not catch.

## Migration files and versions

- **Never edit an already-merged migration.** Environments that ran it will not
  run it again, so an edit silently diverges schemas. Write a new migration.
- **Keep migration versions unique against the main branch.** Git does not
  conflict when two files share a timestamp but differ in slug, yet Ecto refuses
  to migrate. After merging main, compare `priv/repo/migrations/` prefixes and
  rename only your unmerged files to a later timestamp, leaving the body
  unchanged.
- **Do not delete old migrations to undo them.** Write a new migration that
  drops or reverts.

## Indexes on existing tables are concurrent

Create and drop indexes on existing tables with `concurrently: true`. A plain
`CREATE INDEX` blocks writes for the whole build.

`CREATE INDEX CONCURRENTLY` cannot run inside a transaction, so the migration
needs:

```elixir
@disable_ddl_transaction true
@disable_migration_lock true

def change do
  create index(:orders, [:account_id], concurrently: true)
end
```

### Split ALTER TABLE and CREATE INDEX CONCURRENTLY

Never combine them in one migration. `@disable_ddl_transaction` also removes
the transaction from the `ALTER TABLE`. Split into:

1. `ALTER TABLE` in a normal transactional migration.
2. `CREATE INDEX CONCURRENTLY` in a separate migration with
   `@disable_ddl_transaction true` and `@disable_migration_lock true`.

### Concurrent builds on large tables can time out

If the database role has a `statement_timeout` (common on managed Postgres), a
concurrent index build on a large table can be cancelled, leaving an INVALID
index that makes the next deploy fail with `42P07 duplicate_table`. For large
tables, write explicit `up`/`down` that hold one connection with
`repo().checkout(fn -> ... end, timeout: :infinity)`, run
`SET statement_timeout = 0` and `SET lock_timeout = 0`, then
`DROP INDEX CONCURRENTLY IF EXISTS` before `CREATE INDEX CONCURRENTLY IF NOT
EXISTS` so a retry after an interrupted build succeeds.

The `SET` holds only on a session connection. A transaction pooler (for example
PgBouncer or Supavisor in transaction mode) can run the `CREATE` on another
server connection and ignore it. Run migrations through a direct connection
(a separate `MIGRATION_DATABASE_URL`-style setting), never through the pooler.
Enforce the `checkout` pattern for the project's large tables with an
architecture test that scans migrations for `concurrently: true`, so a review
does not have to catch it.

## Fail fast on locks

A DDL statement that waits on a lock blocks every writer queued behind it. For
transactional migrations, set a short `lock_timeout` (and optionally
`statement_timeout`) inside the transaction, either per migration with
`execute "SET LOCAL lock_timeout = '5s'"` or through a shared migration module
whose `after_begin/0` does it. Ecto skips `after_begin/0` under
`@disable_ddl_transaction`.

## Column changes take multiple steps

Changing a column that running code reads or writes is never a single
migration:

- **Adding a NOT NULL column:** add it nullable (or with a constant default),
  deploy code that writes it, backfill, then add the constraint. For a large
  table add a `CHECK (col IS NOT NULL) NOT VALID` constraint, `VALIDATE` it in
  a later migration, then `SET NOT NULL`.
- **Renaming a column:** add the new column, dual-write, backfill, switch
  reads, then drop the old column in a later release. Never rename in place
  while old code is running.
- **Removing a column:** first remove every read and write in code (and from
  the schema), deploy, then drop the column in a later migration. Never add and
  remove columns in the same migration.
- **Adding a foreign key on a large table:** add it with `validate: false`,
  then validate in a separate migration.

## ALTER COLUMN TYPE rebuilds indexes that name the column

Even a type change that skips the table rewrite (`varchar(50)` to
`varchar(100)`, timestamp precision) makes Postgres rebuild every index whose
definition or predicate references the column, under an ACCESS EXCLUSIVE lock.
On a large table with partial indexes on that column, this can outlast deploy
timeouts. Before changing a column type on a large table:

```sql
SELECT indexname FROM pg_indexes
WHERE tablename = '<table>' AND indexdef ILIKE '%<column>%';
```

If large indexes name the column, add a new column and migrate readers instead.

## Backfills

- Keep data backfills out of schema migrations on large tables, or run them in
  their own migration with `@disable_ddl_transaction true`.
- Update in bounded batches (keyset by primary key, a few hundred to a few
  thousand rows per statement) with a short pause between batches. A single
  `UPDATE` over a large table holds locks and bloats the table.
- Writes to indexed columns cannot use HOT updates, so each row rewrites every
  index. Use smaller batches on heavily indexed tables, run off-peak, and watch
  dead tuples.
- Do not reference application schemas in migrations; they change over time.
  Use `execute` with SQL or schemaless queries (`from(o in "orders", ...)`).

## ANALYZE after adding a column that hot queries filter on

Adding a column writes no rows, so autoanalyze does not fire and the planner
has no statistics for it. On a large table, default selectivity estimates can
push the planner off the right index. When a migration adds a column on a large
table that queries will filter on immediately, add a separate follow-up
migration:

```elixir
execute "ANALYZE orders", ""
```

Never put the `ANALYZE` in the same migration as the `ALTER TABLE`; it would
extend the ACCESS EXCLUSIVE lock by its own runtime. For small tables, skip
this and let autoanalyze handle it.

## No redundant leading-column index

Do not add a single-column index on a column that already leads a composite
index. A composite on `(account_id, card_number)` serves `account_id`-only
queries.

```elixir
# Bad - the composite already covers account_id lookups
create unique_index(:cards, [:account_id, :number])
create index(:cards, [:account_id])

# Good
create unique_index(:cards, [:account_id, :number])
```

Column order matters: a composite on `(number, account_id)` does not cover
`account_id`-only queries.

Two exceptions where the standalone index is not redundant:

1. **The composite is partial.** It only serves queries that repeat its
   `WHERE` predicate.
2. **The column is a foreign key with `ON DELETE CASCADE` or `SET NULL`.**
   Postgres does not auto-index foreign keys, and the referential action looks
   up child rows by the FK alone. Without its own index, every parent delete
   seq-scans the child table.

## Partial indexes only serve queries that include their predicate

A partial index (`WHERE deleted_at IS NULL`) is unusable for any query that
does not include the predicate in its `WHERE`, even if results would match.

Before dropping a non-partial index in favor of a partial twin:

1. Grep every Ecto query and raw SQL that touches the same columns and confirm
   each one filters on the partial's predicate.
2. Run `EXPLAIN` on all of them, not just the main list query. Aggregations,
   joins from other tables, and batch lookups often omit the filter.
3. Check production query metrics (APM, `pg_stat_statements`) after deploy.

Prefer fixing the query to include the predicate before dropping the index.

## Table renames require a constraint audit

Postgres does not rename constraints when renaming tables, and Ecto's
`foreign_key_constraint/3` and `unique_constraint/3` infer names from the
current table.

```sql
SELECT conname FROM pg_constraint WHERE conname LIKE 'old_table_%';
```

Rename each one explicitly.

## Keep upserts in sync with unique constraints

`on_conflict` with `conflict_target: [:col1, :col2]` fails with `ERROR 42P10`
if no matching unique index exists. When dropping or changing a unique
constraint, update the upsert code in the same change.

## Seeded rows

A migration that inserts reference data the application requires must be
reproducible wherever the schema is built. If the project loads the test or dev
schema from a schema dump (`structure.sql`) instead of replaying migrations,
confirm the dump includes that data, or seed it elsewhere.

## Schema dump freshness

If CI checks `structure.sql` against the migrations, it runs the check on the
branch merged with the main branch. A branch just under the staleness
threshold locally can exceed it in CI after main adds a migration. When the
local check reports it is close to the limit, merge main first and regenerate
the dump.

## Expression indexes need immutable expressions

Mixing `timestamp` and `timestamptz` in an index expression (for example in
`COALESCE`) casts through the session time zone, which Postgres rejects with
`42P17 functions in index expression must be marked IMMUTABLE`. Use one
timestamp type for columns an expression index combines. Ecto's `:utc_datetime`
migration type creates `timestamp(0)`, not `timestamptz`; add the column as
`:timestamptz` when an expression index combines it with a `timestamptz` column.
