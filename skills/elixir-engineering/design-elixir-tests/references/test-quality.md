# Test Quality and Ownership

## Do not re-test libraries

Test the decision the application makes, not a guarantee that a library or PostgreSQL documents.

- Do not prove that `FOR UPDATE` blocks a second locker, that a unique index rejects a duplicate,
  that Ecto casts a type, that Oban retries or that Phoenix renders an assign. Prove that your code
  asks for the right lock, constraint, cast or retry, and translates the documented result, for
  example `unique_violation` to `{:error, :name_taken}`.
- If you delete the application code and the test still passes, or if it fails only when the library
  changes, the test belongs to the library.
- Prefer atomicity by structure to a race test: a constraint, a conditional upsert or an `update_all`
  with the condition in the query. Then test both branches on one connection. See
  [concurrent-tests.md](concurrent-tests.md) for the exceptions.

## One owner for each behavior matrix

| Layer | Owns | Does not own |
|---|---|---|
| Pure or domain module | Input branches, calculations, validation, state transitions | HTTP, GraphQL, LiveView or Oban wiring |
| Repository or query module | Query semantics, ordering, preload shape, tenant isolation | Domain branches already proved by a service |
| Service or context | Workflow results, writes, eligibility, translation of external results | Worker argument decoding or queue configuration |
| Oban worker | Argument handoff, enqueueing, uniqueness, retry or discard translation | Business scenarios |
| GraphQL | Documents, variables, error envelope, authorization, compatibility | Branches already proved below the transport |
| LiveView | Events, navigation, rendered state, form wiring, scope or session changes | Domain branches and helper details |
| E2E | A critical journey that needs a browser or JavaScript | Validation, edge cases, empty states |

Prove the domain matrix once, then prove that each transport maps representative inputs correctly.
Authorization, tenant isolation, API compatibility and incident regressions can need coverage at more
than one layer. State the distinct contract in each test.

## Strong assertions

- Every execution reaches an assertion. Do not put the only one inside a conditional branch.
- A test that injects a failure proves that the failure ran: assert the log, or the `:DOWN` reason.
- Do not refute a short substring in a page or payload with random ids or tokens. `refute html =~ "40"`
  fails at random. Refute the formatted value, a decoded field or a scoped element.
- Do not pin the size of a registry that new features extend. Two branches that raise the same number
  merge into a wrong count. Assert the structure, or compare with the registry itself.
- Write the expected value by hand. Do not compute it with the code under test, or paste what the program printed.
- Try to pass the test with wrong code: a constant, a moved limit, an ignored argument. If you can, add the example that rejects it.
- Test a provider's mapper against a captured response, not only a fixture built from its documentation.

## Wait for an event

A finite `Process.sleep/1`, or a `receive` with only an `after` clause, is a sleep. Pick the first that fits:

1. **The test owns the signal.** The fake or callback sends the test a message. Use `assert_receive`.
2. **A process exit ends the work.** Monitor it and `assert_receive` its `:DOWN`.
3. **Another process reacts to a third process.** Erlang orders signals only between one sender and
   one receiver, so your own copy proves nothing about the target. Trace the target's `:receive`
   before the action, wait for the exact message, then call the target.
4. **LiveView async work.** Use `render_async/2`.
5. **A boundary outside the BEAM with no event.** Poll with a bound, and name the boundary in a comment.

Mailbox silence does not prove completion. A timeout branch fails the test.

## Isolation

- Telemetry handlers are global. Capture the test pid before you attach one, and forward only events
  that the test process emitted.
- Do not assert global table state such as `all_enqueued() == []` when other tests can commit rows.
  Compare with the ids that existed before the action.
- Pass an explicit `today` or `as_of`. Do not branch on the real calendar.
- Define a helper module before the test module in the file. An async module can start as soon as it loads.
- A flake is a bug in the current change. Do not retry it, skip it or leave it for later.

## Removing tests

Similar source is not redundancy. Merge or remove a test only when the production path, the input
branch, the failure check and the owned boundary all match. Keep separate tests for a distinct
tenant or authorization boundary, a deployed client document, an incident, a provider, currency,
calendar or error branch, or a different side effect.
