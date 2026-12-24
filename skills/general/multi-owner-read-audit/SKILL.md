---
name: multi-owner-read-audit
description: Audit operations that ask several owners in one run (listings, recaps, overviews, reports, multi-step jobs) for reads each owner repeats and for owners that query or scan once per item. Use when such an operation is slow, gains an owner, or has no whole-operation query test.
---

# Multi-owner read audit

Read `AGENTS.md`, `CLAUDE.md`, and the applicable rules. Default to a report;
edit only with implementation authority. In an audit tree, ask the coordinator
for measurements. Read production only when authorized, and never return its rows.

The other read audits start from one suspect pair or one costly read. This one
starts from the operation, because each owner looks correct alone.

## 1. List the operations

Find code that calls several owners and combines their results:

- a registry or a module list that is iterated;
- a builder that calls several contexts (dashboard, overview, periodic recap);
- a job or a pipeline step that runs several services for one tenant.

Search for registries (`sources`, `providers`, `sections`, `steps`), loops over them, and modules named overview, summary, recap, dashboard or report. In an Elixir project, use the search commands in [references/elixir.md](references/elixir.md).

Record the trigger, how often it runs, the owners, and whether a
whole-operation query test exists. Rank by frequency and cost, and start with
the operations that have no test.

## 2. Measure one operation

Build one test fixture where every costly owner passes its early exits. Confirm
that from the queries of each owner: an owner that returns at once hides its cost.

- Count the queries of each owner alone, then of the whole operation, with the
  project's query-capture test helper. List exact repeats by table.
- Add rows of every kind the owners read and compare the queries per table.
  Growth is an N+1.
- Look for a constant count that hides growing work: a `UNION ALL` arm, a
  lateral, or an `OR` per item that scans the same rows again. Only the SQL
  text and the plan show it.

For a repeat, find the caller from the captured stack trace or log.

## 3. Classify each finding

| Finding | Repair |
|---|---|
| The tenant scope reloads its associations or members | Load them on the scope before the first owner, and completely |
| Two owners build the same composition | Build it once and pass it as an argument |
| An owner queries once per item | One query for all items, grouped in memory |
| An owner scans once per item | One CTE, and the arms filter it |
| Same table, other person, date, or horizon | Keep both reads and record why |
| An access recheck | Keep it |

Prove that the inputs are equal before you share a read: same actor, tenant,
date, and horizon. Read lazily, so an owner with nothing to offer does not
trigger a shared read. Do not hide repeats with a cache, global or thread-local state,
or parallel tasks: tasks run the same queries and hold more connections. For
the equivalence proof, follow
[repeated-read-audit](../repeated-read-audit/SKILL.md).

## 4. Guard the repair

Add two tests on a fixture where the costly owners run: more rows of every kind
keep the queries per table equal, and each shared read runs once. Undo the
repair once and confirm that the test fails. Run the tests of every caller of a
changed seam. Do not assert time.

## Report

One row per operation: trigger, owners, queries before and after, exact
repeats, growth per row kind, test. Then the findings by cost, the repeats kept
with their reason, and what you did not measure. State query counts, plan
costs, and latency separately.

When a repair moves, merges, splits or rewrites code, follow [safe-refactor.md](../audit-tree/references/safe-refactor.md): check the tests of each function it changes, and report what is wrong today separately from what the refactor helps.
