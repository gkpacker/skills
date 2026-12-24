---
name: iex-scripts
description: "Write IEx scripts and one-off data operations for Elixir and Ecto: paste pitfalls, validation, previews, bounded batches and rollback. Use for data repairs, backfills, diagnostic queries or production console work."
---

# IEx Scripts & Data Operations

## IEx Syntax Pitfalls

IEx evaluates each expression as soon as it is complete. Code that works in a `.ex` file can behave differently when pasted:

1. **A line that starts with `|>` does not extend the previous line.** IEx pipes the previous *result* into it, so the first line has already run on its own.
2. **After an assignment, that line is a syntax error.** `result = list` followed by `|> Enum.map(...)` fails, and `result` stays bound to `list`. Put the pipeline on one line or wrap all of it in parentheses.
3. **A first line with an effect has already run** by the time you paste the rest. Paste a mutation as one complete expression.

---

## Script Validation Workflow

**Before providing any IEx script or query:**

1. **Read the actual schema files** to verify columns, associations, and primary keys
2. **Check join table structures** (many have no `id` column)
3. **Verify every referenced module and function exists**
4. **Run the script** in the project context (for example with `mix run -e` against a development database) to confirm it executes before handing it over

When you cannot run it, say so. Never run a mutation against production yourself unless the user asks for that exact run.

Never guess column, association, or module names.

---

## Production Safety

- **Never process all users or rows in one in-memory pass.** Use either:
  - a compiled, resumable data operation with deterministic keyset pagination, or
  - an Oban coordinator that inserts per-entity jobs in bounded chunks.
- **Apply every batch limit in the Ecto query before `Repo.all`.** `Enum.take/2`
  or `Enum.chunk_every/2` after an unbounded read is not batching. Use a stable
  `ORDER BY`, a keyset cursor, a database `LIMIT`, and a hard maximum batch size.
- **Always provide a read-only preview query first** that shows what will be affected (e.g., "This will update X records for Y users").
- **The preview authorizes the write.** Mutating functions accept the reviewed
  preview, re-read and lock current rows, and reject stale candidates before
  changing data.
- **Keep transactions small.** Commit each independent entity repair in its own
  transaction and pause briefly between batches.
- **Include a rollback plan** when possible - a reverse script or migration - and record what changed.
- **Keep the work in PostgreSQL.** Never load millions of rows into memory. Use Ecto subqueries and `update_all`/`delete_all` in bounded chunks with a short `Process.sleep/1` between batches.

### Query review before a global operation

1. Confirm the candidate query's `LIMIT` is in the generated SQL.
2. Use keyset pagination, not offsets.
3. Check that the cursor predicate and ordering have a supporting index.
4. Run `EXPLAIN` against representative data and note any intentional sequential scan.
5. Test with more records than the batch size, traverse every cursor, and assert no overlaps or omissions.

---

## Format

- A one-off repair against a cohort that will not grow can be an IEx snippet in the PR description, with the preview line first.
- A repair that needs chunking, resumability, or repeated runs is a compiled module in `lib/` with a test, following the project's conventions for where data operations live.
- Avoid `priv/scripts/*.exs` for production: a release has no Mix. Operators should call compiled preview and repair functions rather than paste implementation code.

---

## Documentation

When the project keeps operator runbooks, record:
- Date and problem description
- Exact preview, repair, resume, and verification calls
- Batch size and index expectations
- Rollback steps, or an explicit statement that a snapshot restore is required
