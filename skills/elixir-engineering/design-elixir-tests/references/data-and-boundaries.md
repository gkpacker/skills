# Test Data and Boundaries

Use the smallest fixture that can affect the expected result.

When a production function produces the state, call it in the setup; do not rebuild it with a
factory override or a private helper. For this, shared helpers, named setups and `parameterize`,
read [Test setup and helpers](../../elixir-rules/references/test-setup-and-helpers.md).

## Factories

- Use the project's factory module (for example `MyApp.Factory`) as the public factory facade.
- Put each schema's factory definitions in its existing schema factory module when the project splits them.
- Split a factory module only by a real domain or schema boundary. Do not create one module for each fixture state.
- Search the factory modules before adding a local data builder.
- Centralize a builder when two or more test files use the same valid defaults and the same persistence semantics.
- Use a derived factory for a stable reusable state. Use explicit overrides for values that define one scenario.
- Keep base factories minimal and valid. Use `sequence/2` for fields that must be unique.
- Keep factory definitions pure. Build associations inside factory definitions, but do not insert an association or unrelated row there.
- Use lazy attributes when each built record needs a distinct association or computed value.
- An arity-one factory owns its overrides. Merge them with `merge_attributes/2`, then call
  `evaluate_lazy_attributes/1` when the factory accepts lazy attributes. Apply overrides before
  deriving dependent fields so explicit associations do not create discarded fixture graphs.
- Use `params_for/2` or `string_params_for/2` for input maps. Use `params_with_assocs/2` only when input creation requires persisted associations.
- Use `build/2` for in-memory schema and pure transformation tests.
- Use `insert/2` only when the contract requires persistence or database behavior.
- `build/2`, `params_for/2`, `string_params_for/2`, and `errors_on/1` do not require `DataCase`.
- Override only fields that define the scenario.
- Give each tenant, process name, key, file, and handler a unique test value.
- Remove any fixture that does not contribute to an assertion.
- Route fixture and setup persistence through the factory. Direct `Repo.insert` may remain when its result, constraint, changeset, or repository API is the contract under test.
- Use `build/2` or `params_for/2` when persistence is unnecessary.
- ExMachina `insert_list` is a convenience loop. It still performs one insert per record and does not provide bulk performance.
- Use an explicit factory-owned bulk helper for large persisted filler sets. Document its schema and persistence contract.
- Do not call an external API from a normal ExUnit test. Route each HTTP client through `Req.Test`, Bypass, or a process-owned behavior mock.

Inspect `test/support/factory.ex` (or the project's equivalent), `DataCase`, and `ConnCase` before
creating a helper. Centralize a helper only when its semantics are identical across callers.

Move a private entity builder into the matching factory module only when at least two test files
share valid defaults and persistence semantics. Keep scenario workflows and action helpers local.

Keep workflow and scenario assembly outside base factories. A factory creates valid data. A focused
test helper can compose several records when that composition is not a reusable schema state. Keep
action, assertion, and transport helpers close to the tests that own them.

For ExMachina mechanics and generated-data choices, read [ex-machina.md](ex-machina.md).
If the project uses a custom ExMachina insert strategy, keep database-dependent defaults there;
a `build/2` call must remain usable without a sandbox.

## Audit reuse opportunities

During a cleanup, inspect private builders, repeated `setup` blocks, inline association graphs,
and copied transport or provider helpers in the selected files. Search the factory modules
and focused test support before proposing a new abstraction.

For each candidate, record its callers, existing alternative, defaults, overrides, persistence,
tenant scope, clock, mocks, and cleanup. Matching syntax alone does not establish shared semantics.
Prioritize repeated expensive setup or a duplicated contract that can drift independently.

| Repeated work | Preferred owner |
| --- | --- |
| Valid schema defaults and associations | Existing schema factory; derive a stable state or use explicit overrides |
| Identical graph of records used by several modules | Focused test-support helper that returns the records each test needs |
| Repeated setup within one behavior group | Local helper or `describe`-scoped setup |
| Sandbox, connection, or mock lifecycle | Existing case template or lifecycle helper |
| Identical transport construction or decoding | Existing boundary helper, while the test keeps its request and assertions |
| Distinct scenario actions or expected results | Keep local to the test that owns the behavior |

For example, an existing helper that inserts a user and attaches an unpersisted preference
is worth considering before copying a similar builder. Check all of its defaults first: a built
association and a persisted association are different contracts.

Likewise, an existing transport helper that builds a request and decodes a response should be
reused only when permissions, response shape, and invocation semantics match the candidate.
A direct function call and a request through the transport prove different boundaries.

## Extract shared setup without sharing state

Share the setup function, not the mutable records it creates. Database fixtures remain inside
each test's sandbox; build-only callers need no sandbox. Each test owns its process names,
mock expectations, external keys, and cleanup.
Keep setup scoped to the cases that need it rather than provisioning every scenario in a module.
Do not move persisted fixtures to `setup_all` to reduce insert counts.

An extraction should preserve these contracts:

1. Explicit owners and tenants stay explicit; the helper does not select another tenant.
2. Overrides apply before dependent associations are built, without creating discarded fixture graphs.
3. Missing attributes and explicit `nil` keep their original meaning.
4. Build-only callers remain independent of persistence; persisted callers retain required stored effects.
5. Fixed dates, provider responses, and scenario-specific mock expectations remain visible at the call site.
6. Existing sandbox ownership, process synchronization, mock verification, and teardown remain intact.

Return named records or context keys. Avoid unrelated boolean modes, caller-name dispatch, hidden actions,
and helpers that run the subject and assert the result during setup.
Do not create a new case template solely to import a builder or attach unrelated fixtures.

After extraction, search the selected area for remaining copies and run all affected callers together.
Review override, tenant, persistence, and lifecycle cases already covered by those tests.
Report each extracted or retained candidate with its callers and the contract that justified the decision.
Fewer helper definitions prove reduced duplication; they do not establish fewer queries or faster execution.

## Repair shared catalog fixtures

Use this workflow for seed-to-factory changes or failures involving a shared unique key
(for example a category slug or a seeded catalog row). The allowed fixture forms and bootstrap
scope belong to the project's shared-unique-key test rule, if it has one.

1. Inventory readers and writers of each key before changing its lifecycle. Include named
   factories, get-or-insert helpers, provider upserts, unboxed callbacks, and indirect factory
   associations. A serial test can still collide with a row committed by an earlier fixture.
2. Separate incidental rows from rows whose keys drive classification or fallback.
   Use unique factory rows for the first group. Preserve canonical keys for the second.
   Read the helper's actual attributes before replacing a fixture: `type`, slug, parent, and
   report-exclusion flags can select a different validation or query path.
3. For canonical readers, check the existing test bootstrap before adding another seed or
   changing serialization. A narrowly scoped, immutable bootstrap can remove competing
   inserts without a test-only production seam. It does not justify seeding the whole catalog
   or changing writers to async.
4. Before changing a bootstrap, audit direct inserts of its keys, catalog counts and listings,
   slug lookups, deletion, and cleanup. Reuse existing rows where the key is the contract.
   Preserve explicit fixture attributes when they distinguish the intended failure from an
   earlier rejection. Retain missing-fallback tests inside their own sandboxes.
5. Validate the affected tests on both a clean and a reused disposable test database.
   A leaked row can hide concurrent inserts on a clean database while causing a direct insert
   to fail on reuse. Never reset a shared dev database. Check bootstrap presence before calling
   a get-or-insert helper so the regression detects missing initialization instead of silently
   repairing it.

When a recurring repository rule needs a source guard, extend its existing owner.
For nested callbacks, qualified calls, or multiline attributes, parse Elixir syntax rather
than matching individual lines. Test prohibited examples and permitted reads, unique keys,
comments, strings, and calls outside the prohibited scope.

## Avoid a sandbox for pure setup

For casting and validation, use `ExUnit.Case, async: true`, build the schema with
the factory, and exercise its changeset. Import
`MyApp.DataCase, only: [errors_on: 1]` when needed; importing that helper does not
check out a database connection. Use `Ecto.Changeset.apply_action/2` to assert the
resulting schema without a write. This does not exercise uniqueness constraints,
foreign keys, timestamps set by persistence, or database defaults. Retain separate
database tests for those contracts.

For presentation that depends on a cached lookup, seed only the test's cache entries
through a helper that owns and cleans them up. That does not make cache misses pure:
an unseeded lookup can still reach the repository and provider. Keep persisted setup,
the sandbox, and provider stubs for persistence, cache-miss, and fallback contracts.
Do not replace those contracts with a cache hit merely to remove database work.

## External boundaries

Prefer a real in-process dependency when it stays fast and deterministic. Do not mock internal
collaborators only to assert implementation steps.

- Use Mox at an explicit behavior boundary when the result translation is the owned contract.
- Use Bypass when HTTP method, path, headers, encoding, or response decoding is the owned contract.
- Use a focused fake when several tests need stable stateful behavior.
- Never call a production external service from an automated test.

Test the application contract with a library, not the library implementation. Keep one narrow
boundary test for serialization or wiring, then test the application branch matrix below it.

## Logs

Keep the suite's configured logger level (commonly `:warning`). Do not lower it and do not add
a new `:logger` primary filter. Preserve any existing narrow filter in `test/test_helper.exs`.

When the exercised path is expected to log at `:warning` or `:error`, capture that log and
assert the stable message. Keep the behavioral oracle (return value, HTTP status, GraphQL
error, persisted effect). The log assertion is additional.

```elixir
log = capture_log(fn ->
  assert {:error, :already_shipped} = Orders.cancel_order(order, user)
end)

assert log =~ "order_cancel_rejected"
refute log =~ user.email
```

Need an `:info` line while the suite stays at `:warning`: use
`capture_log([level: :info], fn -> ... end)` and still assert the message. Do not call
`Logger.configure/1` in an async test; it is a global mutation.

Do not wrap an entire module or an unrelated call tree. Unconditional capture can hide a
crash or a new error the test should expose. Do not change production log strings to make
assertions easier.

## Returned data and persistence

- Use a returned schema when it proves the requested field changes.
- Do not reload that schema only to repeat the same field assertions.
- Reload for a distinct stored effect, preload, database trigger, rollback, isolation check, or concurrent change.
- Keep persistence assertions when the API returns only `:ok` or hides stored data.
