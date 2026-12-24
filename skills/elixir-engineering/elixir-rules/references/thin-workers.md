# Thin Oban Workers

Oban workers are infrastructure translation only. A worker may load an ID, check an infrastructure rate limit, call one domain function, and translate the result into an Oban return tuple. It must not contain Repo or Ecto queries, branching domain decisions, payload composition, or multi-step workflows in `perform/1`.

Why: domain workflows outside the worker are callable from IEx, other entrypoints, and tests without constructing or running a job.

Put the workflow in the owning context, in whatever shape the project uses (a context function, or a `MyApp.{Context}.{Name}Service` module if the project follows a service pattern). Check the project's instructions and rules for its layering.

Jobs are idempotent and retriable. Pass IDs rather than structs in job args.

## Domain and worker result types

The domain function returns one canonical result type:

```elixir
:ok
{:cancel, reason}
{:rate_limited_external, seconds}
{:error, reason}
```

Workers translate those results into Oban's result type:

```elixir
def perform(%Oban.Job{args: %{"account_id" => account_id}}) do
  account_id
  |> AccountSyncService.sync()
  |> to_oban_result()
end

defp to_oban_result(:ok), do: :ok
defp to_oban_result({:cancel, reason}), do: {:cancel, reason}
defp to_oban_result({:rate_limited_external, seconds}), do: {:snooze, seconds}
defp to_oban_result({:error, reason}), do: {:error, reason}
```

The worker does not reinterpret a domain decision. It only maps `{:rate_limited_external, seconds}` to `{:snooze, seconds}` and passes through success, cancellation, and retryable errors.

## Bad

```elixir
def perform(%Oban.Job{args: %{"user_id" => user_id}}) do
  user = Repo.get!(User, user_id)

  if eligible?(user) do
    payload = compose_payload(user)

    case Mailer.deliver(payload) do
      {:ok, _response} -> :ok
      {:error, :rate_limited} -> {:snooze, 60}
      {:error, reason} -> {:error, reason}
    end
  else
    {:cancel, :not_eligible}
  end
end
```

This worker owns loading, eligibility, payload composition, delivery, and error classification. None of it can be reused or tested without Oban.

## Good

```elixir
def perform(%Oban.Job{args: %{"user_id" => user_id}}) do
  user_id
  |> WeeklySummaryService.deliver()
  |> to_oban_result()
end
```

## Coordinators

Coordinator workers may chunk work and enqueue child jobs with `Oban.insert_all/1`. Audience and eligibility queries belong in the context's query layer and are exposed through the context as a list of IDs. Never put inline `import Ecto.Query` and `Repo.all` calls in a coordinator.

```elixir
def perform(%Oban.Job{}) do
  Notifications.list_weekly_summary_user_ids()
  |> Enum.chunk_every(500)
  |> Enum.each(fn user_ids ->
    user_ids
    |> Enum.map(&WeeklySummaryJob.new(%{user_id: &1}))
    |> Oban.insert_all()
  end)

  :ok
end
```

Do not branch around `Oban.insert_all/1` for an empty list; it already inserts nothing. This bulk shape applies only to jobs that do not rely on `unique`; with the basic Oban engine `insert_all` ignores uniqueness, so unique jobs use individual `Oban.insert/1` calls (see [atomic service writes](atomic-service-writes.md)).

Do not add `dry_run` or caller-configurable `delay_seconds` job arguments. Test the domain function directly instead of adding production flags for test control. Use queue concurrency for throughput, and fixed scheduling only for a documented business time, debounce, or provider limit.

When removing a control argument, cancel persisted legacy jobs before the live workflow starts. Do not silently reinterpret a legacy safety argument as a live command.

## Email jobs

Route provider delivery through one shared delivery helper that owns rate-limit handling and provider error translation, if the project has one. The per-job domain function supplies eligibility and composition only.

A retried transactional email must use a stable provider idempotency key per record and email kind, if the provider supports it. With Swoosh, set it via `put_provider_option/3` when the adapter supports it; a custom `header/3` changes the message headers, not the HTTP idempotency header.

## Multiple external calls: one job each

When one result needs N independent external calls, expose N fetch functions plus one finalize function that takes their results, and run each fetch as its own job. Do not add a convenience function that chains the N calls in-process, not even for IEx or tests. A dependent chain (call 2 needs call 1's data) is a pipeline and may be one function.

## Testing

Test domain behavior at the domain level. Worker tests cover only argument handoff and translation into `:ok`, `{:snooze, seconds}`, `{:cancel, reason}`, or `{:error, reason}`. A worker suite with a couple of tests next to a large service suite is the target ratio; a business scenario in a worker test belongs in the service suite.

## Checklist

- Does `perform/1` load only IDs, check infrastructure rate limits, call one domain function, and translate its result?
- Is every Repo or Ecto query outside the worker and coordinator?
- Are eligibility, branching, payload composition, and multi-step workflows in the domain layer?
- Does the domain function return only the canonical result type?
- Does external rate limiting become `{:rate_limited_external, seconds}` in the domain and `{:snooze, seconds}` in the worker?
- Does a coordinator get IDs through the context, chunk them, and preserve the jobs' uniqueness contract?
- Is the job free of `dry_run` and caller-configurable `delay_seconds` arguments?
- Are domain scenarios tested in the domain suite and only translation tested in the worker suite?
