# A Service Step's Writes Are Atomic, and External Calls Sit Outside Them

A domain step that writes more than once wraps those writes in a single
transaction, using the project's transaction helper (`Repo.transact/1`,
`Repo.transaction/1`, `Ecto.Multi`, or a project wrapper). The external call
that produced the data goes **before** the transaction, never inside it.

Why: Oban retries the whole `perform/1`, so a half-applied step re-applies the
writes that landed on top of partial state, and the writes that did not land are
invisible to anything downstream.

## The shape

```elixir
def sync(account_id) do
  with {:ok, account} <- fetch_account(account_id),
       {:ok, response} <- fetch_from_provider(account) do   # HTTP, outside
    persist(account, response)
  end
end

defp persist(account, response) do
  Repo.transact(fn ->
    with {:ok, records} <- upsert_records(account, response),
         {:ok, account} <- mark_synced(account),
         :ok <- enqueue_downstream(records) do
      {:ok, records}
    end
  end)
end
```

## The rules

- **One step, one transaction.** If a step persists entities, stamps a status,
  and enqueues follow-up work, those commit together or not at all.
- **Keep transaction boundaries explicit.** Open one transaction at the
  workflow entry point and call explicitly named `*_in_transaction` functions
  for the writes it combines. Do not pass a callback into a domain service to
  add more writes to that service's transaction.
- **No network inside a transaction.** A provider call inside a transaction
  holds a DB connection, and often a row lock, across latency you do not
  control. Fetch first, bind the response, then open the transaction.
- **A remote feature flag lookup is a network call.** Flag clients that call a
  remote service on a cold cache count. Read the flag before the outermost
  transaction; a function that can run inside a caller's transaction takes the
  flag value as an argument.
- **Oban inserts belong inside.** Oban jobs are rows in the same database, so
  a job enqueued in the transaction becomes visible only if the data it depends
  on committed. The job's own `perform/1` still re-reads its inputs by ID.
- **Do not batch `unique` jobs into `Oban.insert_all`.** With the basic
  (non-Pro) Oban engine, `insert_all` ignores the `unique` option, so the
  dedup silently disappears. Only `Oban.insert/1` dedups there. A loop of
  `insert/1` over a small number of unique jobs is correct. An existing
  `insert_all` of unique jobs is not evidence it is safe. See
  [thin workers](thin-workers.md) for the worker side.
- **A unique conflict with an executing job is not coverage.** A job enqueued
  because data changed must run after that change commits. When `Oban.insert/1`
  returns `conflict?: true` for a job in `executing` state, the running job may
  have read the old state; schedule a follow-up whose `unique` states exclude
  `:executing`.
- **Never swallow a failed enqueue.** Logging an enqueue error and returning
  `:ok` turns a retryable failure into silent data loss. Return
  `{:error, reason}` and let the step roll back.
- **A single write needs no transaction.** One `Repo.update` or one
  `Oban.insert` is already atomic. Wrapping it adds a round trip and implies
  something else is being protected.
- **An outcome that is not a failure must commit.** A step that ends in
  `{:cancel, reason}` after doing real work returns `{:ok, ...}` from the
  transaction body and is translated to the cancellation after the commit.
  Returning `{:error, _}` would roll back the work the cancellation reports.

## Serializing per entity

"Serialize work per user/order/conversation" tempts a `SELECT ... FOR UPDATE`
at the top of the step, which silently pulls the external call inside the
lock. The DB checkout then lasts as long as the provider takes; past the
connection timeout the transaction rolls back, and every retry repeats the same
shape.

Serialize without holding a connection across the network call:

- Oban `unique` on the entity key, or a queue with concurrency 1, when one job
  per entity at a time is acceptable.
- A short `FOR UPDATE` taken **inside** the persistence transaction only, after
  the external call has returned.

Never take a row lock, advisory lock, or open transaction before an external
call.

## The savepoint trap

Catching `{:error, %Ecto.Changeset{}}` from a `Repo.insert`/`update` inside a
transaction is not enough when the failure came from the database (a constraint
violation). The failed statement aborted the Postgres transaction, so the next
statement raises `ERROR 25P02 (in_failed_sql_transaction)`. If the step
continues after a fallible write instead of rolling back, that write needs
`mode: :savepoint`.

## The nested rollback trap

A nested `Repo.transaction`/`transact` inside a caller-owned transaction does
not get its own savepoint: its `{:error, _}` rolls back the **outer**
transaction, and the caller's next statement raises
`DBConnection.ConnectionError transaction rolling back`. Return read outcomes
such as `:not_found` before opening a transaction, never from inside one.

## Retried external charges reuse one identity

An operation that charges or creates something at a provider and can be
retried (user double-submit, job retry) must reserve one stable request
identity before the call and reuse it on every retry, so the provider sees one
request. Client-side disabled buttons do not enforce this. Pass the identity
as the provider's idempotency key where supported.

## Checklist

- [ ] Does this step write more than once? If yes, is it in one transaction?
- [ ] Does a not-found or validation outcome return before the transaction opens?
- [ ] Is every HTTP/provider call, including remote flag lookups, above the outermost transaction?
- [ ] Does a "serialize per entity" request put a lock around a network call? If yes, move the lock inside the persistence transaction.
- [ ] Are the step's Oban inserts inside the transaction?
- [ ] Does any enqueue result get logged and dropped instead of returned?
- [ ] Does a `{:cancel, _}` outcome that did real work still commit?
- [ ] Does any fallible write have statements after it that need `mode: :savepoint`?
