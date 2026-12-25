---
name: design-elixir-tests
description: "Design, write, review and repair focused ExUnit tests for Elixir and Phoenix: layer ownership, fixtures, Mox, LiveView, GraphQL, Oban, async isolation and property tests. Use when adding, splitting, consolidating or fixing Elixir tests."
---

# Design Elixir Tests

Create the smallest durable test that proves the owned behavior. The project's own test rules win
over this skill. The policy behind it is in [references/test-quality.md](references/test-quality.md). To write tests first, or when a test is hard to write, read [references/tdd-principles.md](references/tdd-principles.md).

## Establish the contract

1. Read `AGENTS.md`, `CLAUDE.md`, the project's test rules and [references/test-quality.md](references/test-quality.md).
2. Inspect the production entry point and its current callers.
3. Search for tests that use the same production path and failure oracle.
4. State the observable behavior and the regression that the test prevents.
5. Identify the lowest layer that can prove the behavior.
6. Confirm that the behavior is an application decision, not a guarantee of Ecto,
   PostgreSQL, Oban, or Phoenix. See "Do not re-test libraries" in the same reference.

Do not start from a coverage gap. Start from a behavior that must remain correct.

## Name and place the test

- Name the direct test for its production subject: `MyApp.OrdersTest` tests `MyApp.Orders`.
- Put a split behavior below the subject namespace: `MyApp.Orders.RefundTest`.
- Do not concatenate the subject and behavior as `MyApp.OrdersRefundTest`.
- Keep the application namespace. Do not create top-level names such as `RefundTest`.
- End each ExUnit module name once with `Test` and each loaded test file with `_test.exs`.
- Put one ExUnit module in one file. Use a snake-case file name that identifies the tested behavior.
- Check the complete test tree for the module name before adding or renaming a module.

The subject namespace makes split ownership clear without implying a new production module. It also
prevents the BEAM from silently replacing a test module that another file already defined.

## Assign one owner

Use the ownership table in [references/test-quality.md](references/test-quality.md).

- Put input branches, calculations, validation, and state transitions in pure or domain tests.
- Put observable query semantics, ordering, preload shape, and tenant isolation in repository tests.
- Prove those contracts through public query or repository results. Do not assert generated SQL,
  Ecto AST, binding names, CTEs, joins, or indexes when a result-level oracle can detect a regression.
- When performance work requires query-plan evidence, record it in the review or benchmark artifact,
  not as an ExUnit test of implementation text.
- Put workflow results, writes, eligibility, and result translation in service tests.
- Put argument mapping, uniqueness, and retry or discard translation in worker tests.
- Put documents, variables, response envelopes, authorization, and compatibility in GraphQL tests.
- Put events, navigation, rendered state, and scope or session changes in LiveView tests.
- Put only browser or JavaScript critical journeys in E2E tests.

At each higher layer, test only the behavior introduced by that layer. Keep repeated coverage only
for a distinct authorization, compatibility, incident, provider, or user-visible contract.

LiveView is the integration seam, not a second domain suite. If `Orders.cancel_order/2`
already rejects every non-cancellable status, the LiveView test for `cancel` proves
the event, the flash, and one persist-or-error outcome. It does not repeat every reject reason.
Read [references/liveview-tests.md](references/liveview-tests.md) before adding LiveView cases for a domain event or extracting a slow LiveView matrix. It covers component rendering, retained route wiring, owner maps, and async synchronization.

Before adding a LiveView, GraphQL, or worker case, search for describe blocks at that layer that
repeat a domain matrix: LiveView event matrices, domain-only LiveView cases, worker tests that
replay service scenarios, and GraphQL tests that replay domain branches. If the project has a
static test audit that reports such clusters, read its report. Those clusters are review leads,
not an automatic deletion list.

Coordinator tests do not re-prove a batch size such as `chunk_every(500)`. Put that contract on
the owning batch or insertion service with cheap changesets. `perform/1` tests
use a handful of rows.

## Apply the test pyramid

Build most behavior matrices at the lowest layer that can detect their regressions.
Use fewer integration tests for database, provider, process, and transport contracts.
Keep browser tests for critical journeys that require browser or JavaScript behavior.
The pyramid guides ownership and feedback cost; it does not prescribe a test-count ratio.

A repository query needs real database results, and a transaction needs its persisted effects.
A domain test cannot replace authorization or compatibility coverage at the boundary that enforces it.
Do not replace those boundaries with mocks merely to make a test smaller.
Use the ownership table above and the diagnostic test guidance below to choose the actual proof.

Before adding or retaining a higher-layer case:

1. Name the lower-layer test that owns each calculation, validation, or state-transition branch.
2. Verify that its assertions detect the specific regression; merely calling the function is insufficient.
3. State the additional failure the higher-layer test detects, such as incorrect argument mapping or authorization.
4. Keep representative wiring cases and distinct boundary regressions; remove repeated domain matrices from the higher layer.

If the lower-layer proof is missing or weak, repair it before removing coverage above it.
A leaf unit test owns its specific behavior, not every workflow that calls it.
Keep service tests for ordering-dependent outcomes, atomic writes, and combined effects that leaf tests cannot prove.

## Compose behavior dimensions

Test independent behavior dimensions separately. Add one representative test that proves they
connect correctly. Avoid the full product of domain cases and transport cases.

For `N` domain variants and `M` presentation variants, prefer `N + M + 1` focused tests over
`N * M` broad tests. Use named cases when several inputs share one production path and oracle.

Do not delete the earlier specific test when a later workflow test depends on its behavior. Remove
the repeated assertions from the later test and keep only its new result.

## Consolidate existing tests

Read [references/test-consolidation.md](references/test-consolidation.md) before merging or removing tests.
It covers repeated response-field checks, candidate evidence, removal maps, and verification.
Shared setup alone does not establish redundancy. Compare the production path, input branch,
owned boundary, side effects, and failure oracles before editing.
Use `test-audit`, when installed, for uncertain test value. For timing claims, use matched before/after runs.
When several agents work in parallel, give each one exclusive files and name one owner for verification.

## Select the test form

- Use an example with an exact expected value for named boundaries and regressions.
- Use `describe "function/arity"` for a public function matrix. Use an event or page name for a web matrix.
- Use a StreamData property for a pure invariant. Read `references/property-tests.md`.
- Use `DataCase` only when the owned contract requires persistence or database semantics.
- Use `ConnCase` or `Phoenix.LiveViewTest` only for web boundary behavior. Read `references/liveview-tests.md` before adding LiveView cases.
- For GraphQL operation work, keep one test module per root query, mutation, or subscription field, one document per module, and no extra query strings in `describe` blocks.
- Use `references/data-and-boundaries.md` for fixtures, fakes, Mox, HTTP boundaries, and logs.
- Use `references/concurrent-tests.md` for processes, ETS ownership, clocks, tasks, and LiveView async work.
- For timing, module splitting, or CI balance, split at coherent `describe` boundaries and compare matched runs.

## Write a diagnostic test

- Name the behavior and condition.
- Arrange only fixtures that can change the expected result.
- Exercise one public production entry point.
- Assert the smallest stable observable result.
- Pattern-match the expected result shape instead of asserting only truthiness or a broad type.
- Prefer exact values, constrained patterns, state changes, persisted effects, or process messages.
- Avoid private steps, call order, broad HTML substrings, and type-only assertions.
- Make a generated case identify its input when it fails.

Use a stable selector or event for LiveView behavior. Pattern-match the client response for GraphQL
behavior. Assert both the returned result and the required side effect for transactional workflows.

## Keep the test deterministic

Before adding `async: false`, a resource group, or independent database
connections, apply the serialization review in
[references/concurrent-tests.md](references/concurrent-tests.md). Identify the
application result first, then the resource that escapes isolation. A dependency,
task, telemetry handler, or database write does not by itself require a serial
module. Do not copy a module's serial reason without inspecting its setup.

Use `async: true` unless the module changes shared process or application state. Give every shared
resource a test-specific identity. Replace finite sleeps with messages, monitors, deterministic
clocks, or framework synchronization.

If a failure depends on timing, run order, a leaked `:telemetry` handler, or a shared clock, fix
that isolation leak in the same change. Do not retry CI or skip the test. Capture the test pid
before `:telemetry.attach/4`; a handler that calls `send(self(), ...)` delivers to the emitter.

Start owned processes with `start_supervised!/1` when supervision is part of the test boundary.
Use `on_exit/1` only for resources that ExUnit or the sandbox does not already restore.

Never hide an unexpected failure with a broad rescue, permissive mock, or unconditional log
capture. A test must fail when its owned behavior becomes incorrect.

## Reuse test data

Before copying an existing module's setup, identify which fixture needs a database and which
assertion proves that need. Do not inherit `DataCase` merely to use `errors_on/1`, a factory,
or a seeded cache. Read the setup choices in `references/data-and-boundaries.md` when
testing changesets or cached lookups. Keep fixtures local to the scenarios that need them;
do not share sandbox records across tests through `setup_all` to reduce insert counts.

Search the project's factory module (for example `MyApp.Factory`) and its schema factory modules
before you add a local builder. Move repeated, valid schema states into the matching factory module.
Keep scenario workflows and action helpers in focused test support or in the owning test module.
Read `references/data-and-boundaries.md` before you add or change a factory.

During test cleanup, inspect repeated builders and setup as well as repeated assertions.
Read the reuse audit in [references/data-and-boundaries.md](references/data-and-boundaries.md).
For shared unique keys, committed catalog rows, or seed-to-factory changes, use its
[shared catalog fixture workflow](references/data-and-boundaries.md#repair-shared-catalog-fixtures).
Read [references/ex-machina.md](references/ex-machina.md) for factory overrides, lazy attributes,
derived factories, list construction, and the choice between fixed data, Faker, and StreamData.
Prefer an existing factory or helper, then extract only matching data and lifecycle contracts.
Keep scenario inputs and assertions visible; shared setup does not justify merging distinct tests.

## Verify and report

Follow the local command limits in `CLAUDE.md`. Run the project's test command (see its
`CLAUDE.md`) on the affected paths, and its pre-push or CI check before each push. Required CI
owns the full suite by default. Report pending checks at publication; require them to pass before
a green handoff.

For test consolidation, report the retained contract, removed tests, count change, timing change,
skip change, and coverage result. For a new test, report the owned behavior and verification result.
