# LiveView Tests

LiveView tests prove integration wiring. Domain branch tables belong on the service,
context, form module, or repository that owns the decision.

## What LiveView owns

- `live/2` mount, redirects, and access gates
- `phx-click` / `phx-submit` / `render_hook/3` reaching the domain
- Flash keys, navigation, streams, and rendered selectors
- Param shapes that exist only at the socket (`""` vs `nil`, string ids)
- Scope or session changes that re-render the page

## What LiveView does not own

- Input branch matrices already proved by `Orders.cancel_order/2`
  or another domain entry
- Persistence field tables that a service test already asserts
- Helper implementation details and private function results

## The shape

For one event, prefer:

1. The domain matrix on the service (every reject reason, every valid target).
2. One LiveView success path: hook or click, flash, one visible or persisted effect.
3. One LiveView error path: rejected event, error flash, unchanged row.

Keep extra LiveView cases only when LiveView itself introduces a branch, such as
empty-string params, a second tab, or a scope switch.

A `describe` with more than two tests for one event is a LiveView event-matrix
candidate unless LiveView itself introduces the extra branch. Review it (and any
static test audit report the project provides) before you add another case.

## Speed

`live/2` mounts a process, runs the sandbox, and renders HEEx. Repeating a
service matrix through LiveView multiplies wall time without a new oracle.

Before adding a LiveView case, search for the same production path and failure
oracle at the service layer. If it exists, do not copy it.

Before removing a fixture, inspect both mount and post-event refresh or navigation.
A record can select the lifecycle path without appearing in an assertion. Keep that
fixture only in the cases that need the path and document the dependency. For example,
a page may refresh in place after a successful save only when data exists, and navigate
elsewhere when it does not.

Count mounts in shared setup and helpers, including mounts whose returned view
is discarded. Direct callback tests can inherit an unused routed page. Tests
that insert their own records can mount twice when setup already mounts.
Move setup to its actual consumers; do not share live processes or database
records between tests. Preserve fixtures that select authentication, async work,
or refresh behavior even when no assertion names the fixture.

A provider mock intercepts only its configured call. Import tests can still run
real upload channels, temporary-file IO, parsing, SQL, and page renders. Trace
those operations before calling a mocked flow slow. Use measured
timings, not timeout values or summed JUnit time.

Split a LiveView module at `describe` boundaries when timing reports show it blocking a
worker. Name the split `Subject.BehaviorTest`. Keep one module per file.

## Extract a slow LiveView matrix

Classify assertions before reducing mounts. A small UI count is an outcome, not
an imposed quota: keep each distinct event, authorization boundary, incident,
param mapping, and lifecycle transition that cannot fail below the page.

| Contract | Cheapest real owner | Keep at the route |
|---|---|---|
| Business rules, filtering, provenance, ignore rules | Service or context with real persisted rows | Form maps selected values or preset actions correctly |
| Aggregates, eligibility, pagination ordering | Service or repository | Loaded data reaches the page; next/previous events show the right records |
| Labels, badges, copy attributes, empty states | Existing function component via `render_component/2` | Parent opens the right component; navigation and close work |
| Background job request and handoff | Service enqueue assertion; worker handoff test | Submit reaches the workflow and shows its result |

Use this extraction sequence:

1. Map each old test to its current owner, input branch, and failure oracle.
   Search existing lower tests before adding replacements. Calling the same
   leaf does not prove a workflow's combined writes or side effects.
2. Add missing owner assertions before removing route cases. Check saved
   conditions, matching and excluded rows, provenance, and exact job arguments
   at the owner that makes those decisions. Keep the database for these tests.
3. Render existing presentation components with explicit assigns and `build`
   fixtures under `ExUnit.Case` when they do no database work. A supplied stats
   map proves rendering only; it does not prove the query.
4. Keep representative real-route flows. Merge checks of the same response.
   Opening, switching views, returning, and closing can form one coherent
   lifecycle test. Pagination can assert first page, next page, and return in
   one flow; verify both included and excluded records, not just a page label.
5. Keep a real form submit with a selected value and one visible or stored
   result. Keep an invalid submit with an observable error and no writes.
   DOM defaults and edited params are distinct wiring branches when they take
   different paths. Do not replace DOM events with direct callback calls.
6. Record where every removed oracle now lives, including unchanged owner
   tests. Validate all moved and retained owners together. For timings, use
   matched before/after runs; include new owner modules in the after result,
   rather than counting only the smaller LiveView file.

`render_component/2` renders a stateful component once; it does not exercise
its events. Keep component event coverage through a real parent LiveView.
`live_isolated/3` suits a non-routable LiveView whose contract is independent
of its parent. It does not replace route authentication, navigation, or parent
message wiring. Do not add a production export or test-only wrapper solely
for cheaper tests when a public component or domain boundary already exists.

`render_async(view, 5_000)` (LiveView 0.20+) waits for current LiveView async tasks, with a
5-second upper bound. It is not a 5-second sleep. Use it at the lifecycle point
that starts relevant work; repeated calls without new async work add no proof.
Do not remove the needed synchronization, lower timeouts, or skip task failures
to claim a gain. Preserve sandbox ownership until test-owned work completes.

### Primary references

Check the repository's locked versions before applying API advice.

- [Phoenix.LiveViewTest](https://hexdocs.pm/phoenix_live_view/Phoenix.LiveViewTest.html): function components, stateful rendering, routed versus isolated LiveViews, and `render_async`.
- [Phoenix testing contexts](https://hexdocs.pm/phoenix/testing_contexts.html): direct context results and database-backed effects.
- [Ecto SQL Sandbox](https://hexdocs.pm/ecto_sql/Ecto.Adapters.SQL.Sandbox.html): process ownership, test completion, and unique fixture values.
