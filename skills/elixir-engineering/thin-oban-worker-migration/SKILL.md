---
name: thin-oban-worker-migration
description: "Move business logic, queries and provider handling out of Oban workers into domain functions, and keep queued jobs working. Use when a worker calls Repo, decides eligibility, builds messages or loops external requests."
---

# Thin Oban Worker Migration

**Assumption:** this skill assumes the project keeps workers thin and puts domain workflows in context functions or `{Name}Service` modules, with data access in a query/repository layer. Before starting, read the project's agent instructions and rules for its actual layering and naming, and follow those where they differ from this skill.

When `elixir-rules` is installed, read its thin workers, queue concurrency, and atomic service writes references first.

## Classify the worker

- **Leaf worker:** load minimal IDs, apply infrastructure throttling, call one domain operation, translate its result.
- **Coordinator:** get candidate IDs through the context's query layer, build child jobs, chunk/schedule them, insert them.
- **Provider fan-out:** one independently retryable job per external request, plus a finalize operation for combined results.

Do not hide independent external calls inside a convenience function.

## Extract the workflow

Move into the owning context:

- record loading and eligibility;
- domain branching and transactions;
- payload composition;
- provider error classification;
- dependent multi-step workflows;
- cancellation and retry decisions.

Move inline Ecto into the project's query layer (see `repository-query-migration`, when installed, if the project uses Queries and Repository modules).

The domain operation returns only:

```elixir
:ok
{:cancel, reason}
{:rate_limited_external, seconds}
{:error, reason}
```

The worker maps external rate limiting to `{:snooze, seconds}` and passes through the rest. A snooze does not use up an attempt, so keep `seconds` above zero and give repeated snoozes a limit. Use a shared result translator if the project has one.

## Preserve the serialized contract

Do not change worker module names, args, queues, priorities, uniqueness, retries, cron entries, or scheduling unless the task requires it. Persisted jobs reference the module name and args. Pass IDs, not structs.

## Email and notification jobs

Put eligibility and composition in the domain layer. Use the project's shared email delivery helper and push dispatcher if they exist, rather than handling provider errors per job.

## Tests

- Move business scenarios into domain/service tests.
- Keep worker tests for argument handoff, enqueueing, uniqueness, and result translation.
- Cover idempotency, cancellation, provider rate limits, and retryable errors.
- For coordinators, assert selected IDs, chunking, and child job args without duplicating domain behavior.

Check Oban configuration compatibility, then run the project's checks and the affected tests. Report what moved and what you did not run. Commit, push, or open a pull request only when asked.
