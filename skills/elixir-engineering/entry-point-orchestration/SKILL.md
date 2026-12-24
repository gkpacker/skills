---
name: entry-point-orchestration
description: "Move a workflow or calculation that LiveViews, GraphQL, controllers, AI tools and Oban workers each rebuild into one domain service, and leave thin callers. Use when two or more entrypoints duplicate rules, writes or figures."
---

# Entrypoint Service Orchestration

Find the project's best existing write service (a `*CreationService` that takes a Request) and read service and copy their shape. If AI and MCP tools already share one registry module, preserve it as the shared execution boundary. The project's own rules and commands win over this skill.

## Decide whether to extract

Extract when at least two callers duplicate domain behavior or a worker owns a reusable workflow. Do not extract a wrapper around one facade call. When installed, use `repository-query-migration` first if the candidate performs direct data access, and `form-module-migration` separately if a LiveView also owns casting, defaults, and form validation.

## Inventory the operation

Trace LiveView, resolver, AI/MCP, worker, and IEx callers. Separate:

- transport parsing and response decoration;
- shared validation and authorization;
- domain branching and transaction boundaries;
- reusable calculations;
- persistence and provider calls;
- analytics and UI side effects.

Add characterization tests before moving uncertain behavior.

## Command services

Create:

```text
lib/my_app/{context}/{action}_service.ex
lib/my_app/{context}/{action}_service/request.ex
test/my_app/{context}/{action}_service_test.exs
```

The `Request` must:

- define fields and types with a struct;
- accept atom and string keys through `from_map/1`;
- normalize nested modes into nested structs;
- project to downstream domain attributes;
- contain no Repo, authorization, analytics, Gettext, or transport code.

The service must accept an authorized scope, actor, and Request/map. It owns shared validation, attacker-controlled foreign-key validation, authorization, idempotency, branching, transactions, and dependent orchestration.

Return `{:ok, result}` or `{:error, domain_error | Ecto.Changeset.t()}`.

## Read services

Create a read service when multiple surfaces assemble the same calculation or aggregation. Return a documented Result struct or stable transport-neutral map containing native `Decimal`, `Date`, and domain structs.

Do not return Phoenix assigns, Absinthe shapes, display-currency values, localized sentences, MCP markdown, chart JSON, or client-specific field names.

## Thin every boundary

Each caller must only:

1. authenticate and resolve transport scope;
2. parse transport input;
3. call one facade/service operation;
4. translate the result;
5. perform transport analytics and presentation.

For entity IDs, the service must authorize against the entity's own tenant (owner, organization, or workspace). For collection/create operations, consume the concrete authorized scope.

## Compatibility

Preserve GraphQL types and nullability, MCP names and schemas, LiveView events/messages, and Oban arguments. Keep legacy low-level context functions until all callers are migrated.

## Tests

- Request: atom/string keys, defaults, nested options, projection.
- Service: authorization, validation, branching, idempotency, atomicity, errors.
- Boundary: translation, error envelope, analytics, and presentation only.
- Parity: before the move, lock equivalent inputs to the same result on every surface. Delete these tests once every surface calls the service; the service test then owns the result.
- Tenant safety: positive and two-actor negative cases.

Run the project's checks and the affected tests, and exercise the main changed surface. Report which callers moved, which remain, and what you did not run. Commit, push, or open a pull request only when asked.
