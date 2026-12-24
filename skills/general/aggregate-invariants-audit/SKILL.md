---
name: aggregate-invariants-audit
description: Audit business invariants, aggregate ownership, state transitions, and consistency boundaries. Use when reviewing which writes must commit together, conflicting mutation paths, concurrent updates, or a context split that changes transaction ownership. Produces a report; it does not prescribe an aggregate per table or introduce new infrastructure.
---

# Aggregate Invariants Audit

Identify the business fact that must remain true and the owner that enforces it
across every mutation path. A model association or transaction block alone does
not define an aggregate or prove its invariants.

## Bound the investigation

An audit request authorizes source/test inspection and a report, not business
rule changes, migrations, production experiments, or external effects. Store
working evidence in an ignored scratch directory (for example `.context/`), or
report inline if file access is unavailable. Honor existing authorization for
scoped fixes; use isolated fixtures for a needed reproduction under the
project's instructions.

Read AGENTS.md, CLAUDE.md, and the project's rules for atomic writes, data
access, tenant scoping and the selected domain. Use the project's
test-design skill, when installed, for proof design. Do not invent an invariant from a field name,
fixture, or intuition about how the business should behave.

Select a workflow and name its authoritative policy, state, and mutation entrypoints.
When policy is unclear, report the decision needed before recommending code.

## Build the invariant matrix

| Invariant / policy source | Owner and identity | Mutators | Valid transitions | Commit boundary / external effects | Existing proof / gap |
| --- | --- | --- | --- | --- | --- |

Express an invariant as an observable proposition: which values or records must
agree, when they must agree, and which outcomes are permitted on failure.
Separate required immediate consistency from explicitly accepted delayed
convergence. For delayed effects, identify the recovery owner and observable
completion state rather than assuming eventual success.

Trace create, update, delete, bulk operations, imports, external sync, workers,
reconciliation, and operator paths that actually reach the affected state.
Include model validations, database constraints, conditional writes, and bypasses of
the proposed owner. Similar function names are not proof of the same contract.

## Test the consistency boundary

- Identify the command owner and every record it must protect. A table is
  storage shape; one aggregate can span tables, and one context can contain
  several independent consistency boundaries.
- Trace state loaded before a transaction, concurrent reads, lock order,
  conditional writes, and constraint failures. Explain the actual interleaving
  that can break the invariant; do not infer races from the absence of a lock.
- Follow failures after each write and enqueue. Confirm rollback or the
  documented partial-result contract, including chunked workflows.
- Inspect nested transactions and savepoints against the project's write rules.
  Do not assume a nested service call has independent rollback semantics.
- Separate provider effects from database atomicity. Inspect stable operation
  identity, ambiguous outcomes, repeated calls, and reconciliation where the
  workflow uses them. Job uniqueness does not by itself prove business idempotency.
- Compare all mutation paths with the same state transition. Creation and
  update can require different validation timing while protecting one invariant.
- Distinguish a read projection from authoritative state. A stale projection
  does not necessarily break a write invariant; record its freshness contract.

For concrete local patterns, find existing transaction owners (in an Elixir
project, see [references/elixir.md](references/elixir.md)). They are examples
to trace, not declarations that every operation has the same boundary.

## Judge the aggregate design

Start from the invariants in the matrix, then compare each cluster of records
that commits together with the smallest cluster those invariants need.

- Too large: a write loads or locks children that no invariant reads, or two
  independent actions conflict on one row. Show the contention or load cost.
- Too small: a rule spans two owners, and a caller must remember to call both.
- Reference by ID: a writer changes another aggregate through an association
  or nested write. Only that aggregate's owner should change it.
- Moved owner: for an invariant between two aggregates, list every command that
  can change either side's owner, tenant, parent or status (move, archive,
  delete, merge). Each must carry, release or refuse the other side.
- Compare the filter of the read that shows a record with the filter of the
  write that guards it. A row one sees and the other does not is stuck.
- Follow a lock into the data-access code before you claim a race or a deadlock, and
  find every writer of a derived flag the invariant reads.
- One aggregate per transaction is a default. Accept a wider transaction when
  the business needs both facts at once, and name that rule.
- For a rule across aggregates, ask what the user sees if the second change is
  seconds late. If that is acceptable, a durable job after the first commit can
  carry it. If not, keep one transaction.

A proposed split must name where a shared invariant still lives. Do not enlarge
one aggregate to every related table, split an existing atomic operation for
folder symmetry, or prescribe locks, sagas, events, or an outbox without a
verified requirement that the current mechanisms cannot satisfy.

## Establish proof and report

For each claim, map the existing test owner and a credible failing sequence.
Inspect whether its oracle proves stored effects, rollback, error translation,
and the actual competing path. A mock success or a final count alone may miss
the decision under review. Do not add a test for every helper or delete
concurrency coverage because two cases share setup.

Use bounded, deterministic synchronization for an authorized concurrency
reproduction; follow the test skill instead of timing assertions or sleeps.
Report unexecuted scenarios as proof gaps, not reproduced failures.

Return the matrix, traced transition/commit diagram, and prioritized findings.
For each finding include policy and code evidence, mutation paths, the failure
sequence, affected data, current safeguards, and the smallest repair or next
check. Label confirmed defects, uncertain policies, justified eventual
consistency, and missing proof separately.

Route an ownership split to [domain-boundary-audit](../domain-boundary-audit/SKILL.md);
route permission questions to [authorization-scope-audit](../authorization-scope-audit/SKILL.md)
and erasure/retention to [data-lifecycle-audit](../data-lifecycle-audit/SKILL.md).
Follow the project's instructions for an authorized fix, including owning
regression tests and diagrams for changed workflows.
