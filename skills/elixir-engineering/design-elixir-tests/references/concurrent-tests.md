# Concurrent Tests

Use observable synchronization instead of elapsed time.

## Isolation

- Use `async: true` when the module does not mutate shared state.
- Use `async: false` only with a specific stated reason (for example `@moduletag serial_reason: "..."`).
- Restore application configuration in `on_exit/1`.
- Use unique names for processes, telemetry handlers, files, and external-store keys.
- Do not compare global counts from an async test.
- Capture the test pid before `:telemetry.attach/4`. Do not call `send(self(), ...)` inside a telemetry handler. `self()` is the emitter, so a concurrent LiveView or GenServer receives the message and can crash.
- When you find a flake, fix the isolation leak in the same change. Do not leave it.

Assert the state owned by the test. For a lease or session, assert that its identifier disappears
instead of asserting a process-wide active count.

For `Sandbox.unboxed_run/2`, clean up indirect writes as well as fixture rows.
Scope every cleanup delete to the fixture's IDs. Never `Repo.delete_all/1` a
whole table: it removes catalog rows that seed tests commit. Insert the owner
row first and register `on_exit/1` before the rest of the graph, so a failed
seed cannot leave rows that collide with the next run's factory sequences.
Oban job arguments have no cascading foreign key: delete only jobs identified
by the fixture's IDs. Set relevant feature flags explicitly so cleanup is
tested with side effects enabled, independent of prior tests or defaults.

## Concurrency groups

When a module conflicts only with a known set of modules (one named process,
one feature's configuration key, one ETS table), use
`use ..., async: true, group: :resource_name` (ExUnit 1.18+). ExUnit runs the modules of one
group serially with each other and concurrently with every other async module.
Name the group after the resource, and add every module that touches the
resource. Keep `async: false` for state that any async test can observe: the
Logger level, Mox global mode, unboxed writes, DDL, or a configuration key
that many features read.

Inventory readers as well as writers before assigning a group. A group only
coordinates its own modules; restoring env in `on_exit/1` does not protect an
ungrouped reader while the test runs. Do not group a module that also mutates
another shared resource without checking the combined conflict set.

## Review before choosing serialization

For a new test or a serial-module cleanup, record:

1. The public application entry point, exact result or stored effect, and credible
   regression that makes the assertion fail.
2. The actual shared resource and every conflicting reader or writer. An
   existing serial reason is a search lead, not evidence of current usage.
3. Whether test-owned identities, existing process-owned configuration,
   private HTTP/mock ownership, or filtered telemetry remove that conflict.
4. The chosen form: ordinary async, a complete resource group, a narrow serial
   integration module, or removal with a named retained proof.

A process-owned configuration override isolates only code that already reads
through that override; it cannot isolate a direct `Application.get_env/3` read.
Give persisted fixtures unique natural keys when the behavior permits it.
Do not invent a production seam or an advisory lock to make the test async.

For a rate limiter, supply a unique bucket or key per test. Keep that one
bucket shared across all users and calls within the scenario so the limit
remains the contract. Clearing the bucket must use that same test-owned key.
Process-owned configuration alone does not isolate a persisted default key.

Inspect the current override implementation before retaining an old serial
tag. A feature-flag or config override that already uses process ownership
does not require serialization by itself, and can pair with private mock
expectations.

Do not clear a shared cache to arrange an unrelated service test. Use only
the test's keys where possible. Keep a serial cache-owner test when clearing
the complete table or changing its lifecycle is itself the contract.
Route HTTP through existing owned `Req.Test` stubs (or Bypass), and filter telemetry by
the emitting test process or the exact owned identity for child-process work.

Split mixed modules only after reviewing their retained setup. Moving plain
tests into an async file changes sandbox and mock ownership; spawned work
must have access to that test's resources and finish before teardown.

## Real PostgreSQL concurrency

Follow "Do not re-test libraries" in [test-quality.md](test-quality.md). A second
connection proves what PostgreSQL does. The application's test proves what the
application decides with that result, and one sandbox connection can arrange every result.

| The test proves | Form |
| --- | --- |
| PostgreSQL blocks a second `FOR UPDATE`, which lock modes conflict, a unique index rejects a duplicate, or a lock timeout fires | No test. The library owns it. Delete the module after the row below it exists. |
| Our code returns the right result after it loses a race | One connection: insert the winning row first, then call the code |
| Our code maps `unique_violation` to a changeset or domain error | One connection: insert the conflicting row, then assert the translated error and unchanged stored state |
| Our code translates a lock timeout, cancel, or retry result | Make the persistence step return the constructed `%Postgrex.Error{}` or `{:error, :lock_not_available}` and assert the domain result at the public entry point |
| A limit, a single charge, a claim, or get-or-create stays correct under concurrent callers | No race test. Make it one atomic statement (constraint, conditional upsert, conditional `update_all`) and test both branches on one connection |
| A lock-read-decide workflow decides on a stale read | Rewrite the decision as one conditional statement, or move it inside the locked read. Then the sequential winner-first test is the complete proof |
| Two real workflows of ours deadlocked (`40P01`) in an incident because of our lock order | Separate connections, serial, incident named in the serial reason. Run both workflows, and assert that both complete and the stored state is correct |

A `pg_blocking_pids`-based helper may synchronize a deadlock regression so
that the contested order certainly happens. Do not use it as the assertion.

For a deadlock regression, force the conflicting order between the real
workflows and verify the pre-fix failure when it can be run safely. A holder
that takes all locks before the other workflow starts cannot prove an
inverted lock order. Assert both workflow results and their stored effects;
SQL text, lock-mode compatibility, and waiting are not the result contract.

To retire an unboxed module, write the one-connection proof of each application
decision it covered in the owning module first, run both, then delete the
unboxed module and its serial reason. Keep exact quota boundaries,
created/updated results, provider error translation, and absence of writes at
their owning layer.

When a module mixes plain tests with a deadlock regression, split it. The
plain tests stay async, and only the regression module is serial. Give
unboxed fixtures unique keys, and do not count rows across the whole table in
an assertion.

## ETS ownership

- Prefer an unnamed table for an isolated unit test. Let the test process own it and pass its table identifier to the subject.
- Let a long-lived application or supervised process own a shared named table.
- Keep tests that mutate a shared named table serial. Give each test unique keys when possible.
- Clear only the test's keys. Use `:ets.delete_all_objects/1` only when the serial test owns the complete table state.
- Never delete and recreate an application-owned table from a test process. The recreated table disappears when that process exits.
- Do not hide a missing application table with a rescue or a test-only owner. Let the missing-table invariant fail visibly.
- Test missing-table behavior through an injected table identifier or cache boundary. Do not delete the running application's global table.

Use `start_supervised!/1` when the behavior under test includes an ETS owner process lifecycle. Do
not add a dedicated owner only to keep a global table alive after another test deletes it.

## Process completion

- Send a test message from a controlled boundary and use `assert_receive`.
- Monitor a spawned process and assert its `:DOWN` message.
- Use a supervised task reference when the production API exposes one.
- Deliver timer messages directly when the timer action is the contract.
- Pass an explicit date (`today:`, `as_of:`) or inject a clock for expiry and calendar behavior. Do not add process-dictionary pins or `$callers` inheritance.
- Never use `Process.sleep/1` to wait for application behavior.
- Block a controlled fake with messages and release it after the required observation.
- When another process must react to a signal from a third process (a monitor `:DOWN`, a supervisor
  `:EXIT`, a `GenServer.call` from a task, a LiveView `send_update`), seeing your own copy proves
  nothing: Erlang orders signals only per sender pair. Use a trace-based mailbox barrier: start
  `:erlang.trace(target, true, [:receive])` before the action, wait for the trace of the exact
  message, then call the target (for example `:sys.get_state/1`) so it has handled that message.
- Use bounded polling only for a boundary outside the BEAM with no event (PostgreSQL lock waits,
  WebDriver, Redis expiry), with a comment naming that boundary (or the marker the project's test
  audit requires). A `receive` with only a finite `after` clause is a sleep too.
- Make every timeout branch fail. Do not return `:ok` when the expected event is absent.
- Do not treat mailbox silence as completion. Assert a final message or a monitored process exit.

Keep a bounded timeout only around the final observable message. A longer sleep does not prove
completion and increases CI latency.

Start a process only when the test owns concurrency, failure propagation, or lifecycle behavior.
Call pure and synchronous functions directly.

## LiveView async work

Use `render_async/2` (LiveView 0.20+) for work started by `assign_async`, `start_async`, or
`stream_async`. Call it again after an event that starts more async work.

A mount-only test can leak work too. If the page starts database-backed async
loads, retain the returned view and await completion even when the assertions
only use HTML. A shared mount helper can return the settled HTML when every
caller tests loaded state. Keep loading-state and cancellation tests explicit;
do not globally force every mount to settle.

For updates that another process pushes (`send_update/3`, PubSub, `send/2`), do not poll `render/1`.
Trace the LiveView pid before the action and barrier on the update, then render. Wrap that pattern
in a focused test helper when several tests need it. The ordered list of techniques is in
[test-quality.md](test-quality.md), "Wait for an event".

Do not switch an otherwise isolated LiveView module to `async: false` only to hide teardown noise.
Drain the owned work before the test process releases its sandbox connection.

### Diagnose a LiveView teardown error

Inventory routed mounts, isolated mounts, and indirect mount helpers.
Include component and helper files, but distinguish their
execution boundary: a `live/` path alone does not imply a LiveView mount.
A file without a literal `live` call may mount through a shared helper.

Replay the original file selection and seed before a broad sweep. Different
module ordering can make the same owner-exit race disappear. If attribution is
missing, use a temporary test-side probe to record the test pid, sandbox owner
pid, module, and test name. Match the owner from the error; do not infer ownership
from nearby dot output or numerically adjacent pids. Remove the probe afterward.

Distinguish an exited query client from an exited sandbox owner. A canceled
client can produce a disconnect while its owner remains valid. An owner-exited
error means work outlived the test's database lifetime and must stay visible.
Do not widen a test logger filter to hide it. A passing test count alone does
not establish a clean lifecycle.

Inspect the final action, not only mount synchronization. A component submit
may save the row and send its parent a notification, then return while the parent
reloads the page. Trace and await that message with a mailbox barrier, then drain
any LiveView async work it launches. `render_async` alone does not name or prove
a pending parent notification.
Keep the stored assertions and add the parent-visible result.

Report the exact replay, broad sweep, excluded tests, and any remaining owner
errors separately. No observed error in one run is bounded evidence, not proof
that every scheduling race is absent. Move pure rendering checks independently
of lifecycle repair; retain each domain and boundary oracle.

## Mox and spawned processes

Prefer explicit allowances or dependency injection for spawned processes. Use global Mox only when
the production process cannot receive an allowance, and keep that test module serial.

Drain supervised background work before teardown when it can still use Mox or the database sandbox.
Do not use a global baseline to prove that one task finished.
