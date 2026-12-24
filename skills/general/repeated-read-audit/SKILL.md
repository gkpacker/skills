---
name: repeated-read-audit
description: Audit duplicate reads and recomputation within a request, UI event or job. Use when nested summaries reload the same data, derived views repeat work, or a proposed cache needs evidence of equivalent inputs.
---

# Audit repeated reads

Follow CLAUDE.md, AGENTS.md and the project's data-access, state and tenant
rules. Default to an evidence report. Apply changes only with implementation
authority. Do not run production queries, provider calls or benchmarks as part
of discovery.

## Trace one execution

Pick an entrypoint and one concrete branch. Draw the call tree through
contexts, query execution, association loads and downstream calculations. Include
conditional work, loops and async branches. Two similar call sites on
mutually exclusive paths cannot establish duplicate work.

Record each candidate pair with caller locations and the following key:
actor, tenant, accessible rows, calculation basis, period boundaries, today,
horizon, currency and rates, flags, requested detail, exclusions and freshness.
Trace hidden defaults too. Compare the effective inputs and outputs before
suggesting reuse. A shorter window can miss rows that a longer one covers.
A reread after a lock or mutation can be required for correctness.

For local evidence, capture the queries of one execution (in an Elixir project, with the query probe of `runtime-query-audit`; in an audit tree, request it from the coordinator). Keep exact repeats separate from reads with the same SQL shape and different parameters.

## Propose and prove

- Prefer sharing one prepared result within the operation: load once and pass
  it down. Pass only the values each consumer needs. Keep authorization, writes
  and post-write refreshes in their existing order. Do not introduce a process
  or global cache.
- When only the query or normalization matches, extract that operation and
  preserve distinct reads. Sibling read models often have both compatible and
  incompatible windows; check each pair.
- For authorized measurements follow the local check policy. Reuse the
  project's query-capture helper and the operation's tests. Compare identical
  fixtures and paths, check query multiplicity and assert equal domain results.
  Include a negative fixture where different scopes or dates must stay separate.

Return the call tree, equivalence table, reusable boundary and proof. Label
static duplicate paths, measured query counts and measured latency separately.
Route database plan issues to a query plan review (`query-plan-audit` in an
Elixir project) and differing business meaning to
[rule-owner-audit](../rule-owner-audit/SKILL.md).
