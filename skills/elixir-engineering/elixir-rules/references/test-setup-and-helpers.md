# Test setup and helpers

A test builds a state, acts on it, and checks the result. Build the state the way production
builds it, write each helper once, and let ExUnit own what it already owns.

Why: a helper that writes rows by hand can build a state that production cannot produce, so the
test proves nothing about production. A private helper copied into forty files drifts, and each
copy must change when the contract changes.

## Create state through the application

- When the test depends on a state that a production function produces, call that function in
  the setup: a transition (cancel, pay, confirm, expire), a derived field, or a row that comes
  with side rows (ledger entries, jobs, tokens). The setup then runs the real write path, and a
  broken write fails every test that depends on it.
- Do not write a helper that repeats a production transition, such as a `defp cancel/1` that
  updates `status` and `canceled_at` by hand. Call the production function.
- Use a factory for the rows that the test does not reason about (a user, a category, an
  account) and for an input that only an external system produces (a provider payload).
- A state that only time or an external system produces has one shared helper that edits the
  stored value, named for the event: `expire_last_token/0`, not `update_token/1`.
- A legacy state that production can no longer write but still holds needs a factory. Prove
  that production holds it first (see [Reachable states](reachable-states.md)).
- When the production path is expensive and the test does not reason about that state, the
  factory is correct. Measure the cost before you trade realism for speed.

Reference practice: the tests of `sasa1977/mix_phx_alt` have no factory module. Each test
reaches its state through `test/support/client.ex`, where `register!/1` posts the registration
forms and `login/1` posts the login form. Only `expire_last_token/0` edits a row, because only
time produces that state.

## Helpers

- A `defp` in a test file is vocabulary for that file. Before you add one, search the test
  support modules and the factory for the same body, not the same name.
- When a second file needs the helper, move it to a test support module named for the interface
  or domain that it drives, and import it from the case template or the test. Do not copy it.
- A shared helper has valid defaults that the caller overrides (`register!(params \\ %{})`),
  generators for values that must be unique (`new_email/0`), and returns what the tests read.
- Give a helper two forms when tests need both: one returns `{:ok, _} | {:error, _}` for the
  tests of the failure, and a bang form or an `ok!/1` unwraps for the tests where success is
  only a step.
- Helpers act and build. Assertions stay in the test, except a named assertion helper that
  states one contract.
- A helper that reads a library value in the same way everywhere (assigns of a LiveView, the
  captured log, a decoded response) belongs in the case template.

## Setup

- Use `setup` for what every test of the module or `describe` needs and no test reasons about.
  A value that a test asserts on is written in that test.
- A helper that every test calls on its first line is a setup.
- Compose named setups: `setup [:create_user, :log_in]`. A `describe` cannot be nested, so
  build each group from named functions. Share one across modules with
  `setup {MyApp.Test.Setup, :create_user}`.
- Return from a setup only the keys that the tests read.
- Vary a setup with a tag, not with a copy: `@tag plan: "pro"`, read from the context.
- Let ExUnit own the lifecycle: `start_supervised!/2` for a process, `on_exit/2` to undo a
  global change, `@tag :tmp_dir` for files.

## One behavior, many inputs

| The tests differ by | Use |
|---|---|
| Input and expected value, on one path with one oracle | A `for` that generates one test for each case, with the case in the title |
| The same, when the cases are cheap and one failure that names the case is enough | One test with a table; put the case in the compared value |
| One dimension that the whole module must hold for (adapter, provider, currency, storage) | `use ExUnit.Case, parameterize: [...]` (Elixir 1.18 or later) |
| A large input space with a rule that holds for all of it | A property |
| The branch that they take | Separate tests |

`parameterize` runs every test of the module once for each map and merges the map into the
context. With `async: true` the parameter sets run at the same time.

Do not use `parameterize` when:

- Only some tests of the module vary. Generate those tests with a `for`.
- A test needs an `if` on the parameter. The ExUnit documentation says that parameterized tests
  "may be the wrong solution" then, and to share logic "using regular functions".
- It multiplies an expensive setup and adds no behavior. The documentation warns that abuse
  "may make your test suite slower".

Reference: [ExUnit.Case](https://hexdocs.pm/ex_unit/ExUnit.Case.html) and
[ExUnit.Callbacks](https://hexdocs.pm/ex_unit/ExUnit.Callbacks.html).
