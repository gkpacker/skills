# Test seeds never write a shared unique key across sandboxes

Every async test runs in its own SQL sandbox transaction, but a unique index is
shared. Two tests that insert the same natural key (an exchange rate for one
`(currency, date)`, a system category `key`, a literal email) block on each
other until one transaction ends. A second cross-test wait (another fixed key,
an advisory lock) closes a deadlock cycle (`40P01`), and CI shows a deadlock or a
checkout timeout that a local run never reproduces. A transaction-scoped advisory
lock does not fix this; it adds one more edge to the cycle.

## Rule

- A fixture that many async tests seed with the same natural key must not reach
  the database. Keep it in a process-scoped seam that the domain reads first for
  the opted-in test and its `$callers`, and give per-test rows a unique value
  when they must persist.
- Never serialize sandboxed writers with `pg_advisory_xact_lock`.
- A row that an unboxed test commits and never deletes outlives the VM, and
  `System.unique_integer/1` restarts with the VM. A persisted factory key needs a
  per-run token (`Ecto.UUID.generate/0`), not only a sequence.
- Let the factory sequence supply every unique column: user email, tax id,
  external provider id, slug. Never write `insert(:user, email: "user1@example.com")`
  or a literal tax id in an async test. When a test must assert on the value,
  interpolate a unique value or compare against the built struct's field.
- Provider fixtures carry their own unique ids too (a connector id, a sync
  fixture's category key). Use the factory's id and reuse it in payloads and
  assertions. Keep a canonical id only when the behavior depends on that
  institution or provider.
- A system or seeded row (for example a fallback category with a fixed key) can
  already exist in CI because the test helper commits it before the suite starts.
  `insert(:category, key: "category.other")` passes on a clean local database and
  fails in CI with `Ecto.ConstraintError`. Use the factory default (unique key),
  or the project's get-or-insert helper when the test needs the real key. Do not
  expand the bootstrap to the full catalog or mutate shared rows in async tests.
- When the domain classifies on a fixed key and no seam exists, run the module
  with `async: false` and a specific `serial_reason`. A serial module does not
  make a key free: canonical rows committed by unboxed seed tests still exist.
- Inside `Sandbox.unboxed_run`, the rows commit. Read a seeded fallback with
  `Repo.get_by!` instead of calling a get-or-insert helper, and do not let a
  factory build a parent the cleanup does not delete (for example
  `insert(:transaction)` building a default category). Pass an existing parent,
  and delete test-owned rows in `on_exit`.
- A benchmark or time-series observation keyed `(source, series_code, date)` is
  such a key. A test that bypasses the sync service writes its own series code;
  a sync test uses a supported code and its own date window.
- If the project has a guard test that fails on a literal key in an async sync
  test, keep it green rather than weakening it.
