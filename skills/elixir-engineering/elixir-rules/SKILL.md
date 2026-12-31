---
name: elixir-rules
description: "Engineering rules for Elixir, Phoenix, Ecto and Oban code: transactions, queries, tenant scope, migrations, workers, forms and CI antipatterns. Use when writing, changing or reviewing code in a Mix project."
---

# Elixir rules

The project's own instructions and rules win over these. A rule that names a pattern the project does not use, such as Queries modules or services, does not ask you to add it.

Read the core rules below for every change. Then open only the references that match the files you touch. Do not load them all.

## Core rules

- **[Minimal scope](references/minimal-scope.md):** build for the current state. Add no flag, backfill, shim, or cutover job that the request did not name. A bug fix gets no kill switch.
- **[Let it crash](references/let-it-crash.md):** never `rescue` into `nil`, `:not_found`, or a string. Cast expected bad input first.
- **[No nested case](references/no-nested-case.md):** put sequential steps in one `with`. Do not use `with` for a single step.
- **[Reachable states](references/reachable-states.md):** add a nil, empty, or legacy branch only when production can still write that shape.
- **[No production code for tests](references/no-prod-code-for-tests.md):** no option, seam, or branch in `lib/` whose only caller is a test.
- **[Ecto validation](references/ecto-validation.md):** use schema types, `cast`, and built-in validators before manual checks.
- **[Shared helpers](references/shared-helpers.md):** search for an existing owner first. Centralize when a second real caller appears.
- **[Service naming](references/service-naming.md):** one domain action per service. No `ManagementService` and no `operation:` dispatch.
- **[Atomic service writes](references/atomic-service-writes.md):** writes that belong together share one transaction. Provider calls go before it, and Oban inserts go inside.
- **[Thin entrypoints](references/thin-entrypoints.md):** parse the input, call one domain operation, translate the result.
- **[Data access](references/ddd-data-access.md):** Queries build, repositories execute, and callers use the context facade. No raw SQL.
- **[Shared seams](references/shared-seam-changes.md):** test a function that runs on almost every request through its callers.

## By what you touch

| You are changing | Read |
|---|---|
| A context, service, or repository that writes | [Writes and effects](references/writes-and-effects.md), [domain values](references/domain-values.md) |
| Queries, preloads, or data loading | [Ecto reads](references/ecto-reads.md) |
| A max, count, or sum per parent row | [Correlated aggregate joins](references/correlated-aggregate-joins.md) |
| A struct, an Ecto schema, or a typespec | [Nilable types](references/nilable-types.md) |
| Data that belongs to a tenant, or any id from a client | [Tenant scoping](references/tenant-scoping.md) |
| A migration | [Migration safety](references/migration-safety.md), [rolling deploys](references/rolling-deploys.md) |
| Job arguments, cached structs, messages, or a public API | [Rolling deploys](references/rolling-deploys.md) |
| An Oban worker | [Thin workers](references/thin-workers.md) |
| An Oban queue, its concurrency, or priority | [Queue concurrency](references/oban-queue-concurrency.md) |
| An HTTP client, integration, or webhook | [External calls](references/external-calls.md) |
| Tokens, credentials, personal data, or logs | [Sensitive data](references/sensitive-data.md) |
| A LiveView form | [LiveView forms](references/liveview-forms.md) |
| Flash messages from a LiveComponent | [LiveComponent flash](references/live-component-flash.md) |
| Fixtures, factories, or async tests with unique keys | [Shared unique keys](references/test-shared-unique-keys.md) |
| A rule with boundaries, or a test that is hard to write | [Decisions and effects](references/decisions-and-effects.md) |
| A mock, stub or fake | [Test doubles](references/test-doubles.md) |
| A test helper, a setup, a factory or many cases of one behavior | [Test setup and helpers](references/test-setup-and-helpers.md) |
| Tests or functions that depend on today or now | [Explicit dates in tests](references/pin-today-test-seam.md) |
| Code that fails on warnings, Dialyzer, Credo, or Sobelow | [Antipatterns](references/elixir-antipatterns.md) |

To design tests, use `design-elixir-tests` when it is installed.

## Load it in every session

A skill loads when the agent judges it relevant. To make sure that it does, add one line to the project's `CLAUDE.md` or `AGENTS.md`, only when the user asks:

```
Before you write or review Elixir code, use the elixir-rules skill.
```
