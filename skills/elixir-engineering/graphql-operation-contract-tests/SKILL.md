---
name: graphql-operation-contract-tests
description: "Write or consolidate Absinthe tests so each operation has one module and one complete document shaped like the client request. Use when adding GraphQL coverage, replacing inline queries or changing a resolver or schema contract."
---

# GraphQL Operation Contract Tests

Treat the project's GraphQL test-document directory (for example `test/support/gql`) as the canonical operation-document directory. The layout and helper names below follow the Wormwood convention; adapt them to the project's helpers, and let the project's CLAUDE.md commands take precedence over plain `mix`.

## Use one real operation

- Keep one complete `.gql` document per operation-focused test module.
- Shape the document like the app request, including the full selection set and variable declarations.
- Load it once with `load_gql/3` or `File.read!/1` at module scope.
- Reuse it across scenarios by changing variables and fixtures.
- Split a test module when it genuinely covers independent operations.

Do not create field-specific, filter-specific, or error-specific document variants. Do not embed operation heredocs or concatenate fragments in tests. Do not add a second query string in a `describe` or `test` when the module document already has the selection set and variables.

If a case needs a field the document does not select, add that field to the canonical document. Omit an optional argument by omitting its variable.

Exceptions are tests whose subject is GraphQL infrastructure itself: introspection, complexity analysis, subscriptions/protocol behavior, malformed-document validation, or backward-compatibility validation of a deliberately old document. State the reason in a comment, or with the project's exception marker.

## One module per operation

- Put one test module per `RootQueries` field in `test/my_app_web/schema/queries/`.
- Name the module `MyAppWeb.Schema.Queries.{Query}QueryTest` in `{query}_query_test.exs`.
- Put one test module per root mutation field in `test/my_app_web/schema/mutations/`.
- Name the module `MyAppWeb.Schema.Mutations.{Mutation}MutationTest` in `{mutation}_mutation_test.exs`.
- Put one test module per root subscription field in `test/my_app_web/schema/subscriptions/`.
- Name the module `MyAppWeb.Schema.Subscriptions.{Subscription}SubscriptionTest` in `{subscription}_subscription_test.exs`.
- Do not keep a second operation module for the same field under a parallel directory such as `test/my_app_web/graphql/`.
- Complexity, introspection, auth, and paid-access tests are infrastructure. They are not a second operation owner.
- A mutation or subscription module may reread a canonical query document after a write.

## Exercise the schema boundary

Use Wormwood/Absinthe rather than calling a resolver directly when testing the public GraphQL contract. Resolver unit tests are appropriate only for pure, non-GraphQL helpers.

Pattern-match concrete response maps:

```elixir
assert {:ok, %{data: %{"updateTransaction" => %{"id" => id, "ignored" => true}}}} =
         query_gql_by(:update_transaction, variables: variables, context: context)
```

Do not use `is_map`, `is_list`, or `is_binary` as the primary oracle.

## Preserve compatibility and scope

- Never narrow existing GraphQL types, nullability, arguments, inputs, or enums.
- Page/list operations use the scope the middleware resolved into `context`.
- Single-entity operations authorize using the entity's own tenant.
- Add a cross-tenant negative and owned-resource positive case for user-controlled IDs.

## Consolidation workflow

1. Identify every `.gql`, inline operation, and `load_gql` used by the test module, including documents inside `describe` blocks.
2. Select or create the single app-shaped canonical document.
3. Move scenario differences into variables. Delete describe-local and field-specific documents.
4. Merge assertions into the operation-focused module under `test/my_app_web/schema/queries/`, `test/my_app_web/schema/mutations/`, or `test/my_app_web/schema/subscriptions/` and delete the duplicate GraphQL module.
5. Run the affected tests and the project's checks as its AGENTS.md or CLAUDE.md says. Report the checks left to CI.
